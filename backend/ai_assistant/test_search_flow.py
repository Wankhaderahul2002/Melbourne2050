"""Focused search-flow regressions: mocked model, real handlers and synthetic SQL."""

from copy import deepcopy
import json
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch

from . import service


CASES = [
    ("Find areas in 2042 with strong transport and healthcare.", 2042, ["transport", "healthcare"]),
    ("Find areas with high healthcare in 2032.", 2032, ["healthcare"]),
    ("Find areas with strong transport, green space and education in 2042.", 2042,
     ["transport", "green_space", "education"]),
]


def search_call(arguments, ident="search", duplicate=False):
    calls = [NS(type="function_call", name="search_areas", arguments=deepcopy(arguments), id=ident)]
    if duplicate:
        calls.append(NS(type="function_call", name="search_areas", arguments=deepcopy(arguments), id=ident + "-duplicate"))
    return NS(steps=calls, output_text="", id=ident + "-interaction")


class SearchFlowTests(unittest.TestCase):
    def setUp(self):
        from .test_function_framework import QueryIntegrationTests
        fixture = QueryIntegrationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        # Extend only this synthetic dataset to cover the requested 2032 case.
        fixture.db.execute("INSERT INTO timeline_year VALUES (2032, 1, 4)")
        fixture.db.execute("""INSERT INTO suburb_position
            SELECT suburb_id, factor_id, 2032, position, raw_value, availability, quality_flag, is_extrapolated
            FROM suburb_position WHERE year=2026""")
        fixture.db.execute("UPDATE suburb_position SET position=85 WHERE suburb_id=1")

    def run_search(self, message, arguments, *, duplicate=False):
        client = Mock()
        evidence = []

        def create(**request):
            if isinstance(request["input"], str):
                self.assertEqual([tool["name"] for tool in request["tools"]], ["search_areas"])
                return search_call(arguments, duplicate=duplicate)
            # A completed search (even empty) must go straight to an explanation.
            self.assertEqual([tool["name"] for tool in request["tools"]], [])
            self.assertEqual(request["generation_config"], {"tool_choice": "none"})
            for part in request["input"]:
                self.assertFalse(part["is_error"])
                evidence.append(json.loads(part["result"][0]["text"]))
            result = evidence[0]
            return NS(steps=[], id="final", output_text=(
                f"Using the stated position bounds {result['constraints']} in {result['year']}, "
                f"{len(result['matches'])} areas match. These are neutral positions, not quality scores."
            ))

        client.interactions.create.side_effect = create
        with patch.object(service, "execute_function", wraps=service.execute_function) as execute:
            result, state = service.chat(message, {}, client)
        execute.assert_called_once_with("search_areas", arguments)
        self.assertEqual(client.interactions.create.call_count, 2)
        self.assertEqual(set(result), {"message", "actions", "data"})
        self.assertEqual(result["actions"], [])
        self.assertEqual(len(result["data"]), 1)
        self.assertEqual(result["data"][0]["function"], "search_areas")
        self.assertEqual(state["previous_interaction_id"], "final")
        self.assertNotIn("tool_not_available", json.dumps(result))
        self.assertNotIn("tool_limit", json.dumps(result))
        return result, evidence

    def test_three_qualitative_search_prompts_return_grounded_results(self):
        for message, year, factors in CASES:
            with self.subTest(message=message):
                bounds = {factor: {"min": 70} for factor in factors}
                result, _ = self.run_search(message, {"year": year, "constraints": bounds, "factors": factors})
                search = result["data"][0]["result"]
                self.assertEqual(search["constraints"], bounds)
                self.assertEqual(search["year"], year)
                self.assertTrue(search["matches"])
                self.assertEqual(search["factors_used"], factors)
                for area in search["matches"]:
                    for factor in factors:
                        self.assertGreaterEqual(area["factors"][factor]["position"], 70)

    def test_empty_search_is_final_without_relaxing_explicit_bounds(self):
        result, _ = self.run_search("Find areas in 2042 with transport above 99.",
                                    {"year": 2042, "constraints": {"transport": {"min": 99}}, "factors": ["transport"]})
        self.assertEqual(result["data"][0]["result"]["matches"], [])
        self.assertIn("0 areas match", result["message"])

    def test_identical_parallel_search_calls_execute_once(self):
        message, year, factors = CASES[0]
        _, evidence = self.run_search(message, {"year": year, "constraints": {factor: {"min": 70} for factor in factors},
                                               "factors": factors}, duplicate=True)
        self.assertEqual(len(evidence), 2)
        self.assertEqual(evidence[0], evidence[1])

    def test_failed_search_can_be_corrected_before_final_answer(self):
        args = {"year": 2042, "constraints": {"transport": {"min": 70}}, "factors": ["transport"]}
        client = Mock()
        client.interactions.create.side_effect = [search_call({**args, "year": 2099}, "invalid"),
                                                 search_call(args, "valid"),
                                                 NS(steps=[], output_text="Returned matching areas for 2042.", id="final")]
        result, _ = service.chat("Find areas in 2042 with strong transport.", {}, client)
        requests = client.interactions.create.call_args_list
        self.assertNotIn("generation_config", requests[1].kwargs)
        self.assertEqual([tool["name"] for tool in requests[1].kwargs["tools"]], ["search_areas"])
        self.assertEqual(requests[2].kwargs["generation_config"], {"tool_choice": "none"})
        self.assertTrue(result["data"][-1]["result"]["matches"])

    def test_model_cannot_replay_completed_search_after_finalization(self):
        args = {"year": 2042, "constraints": {"transport": {"min": 70}}, "factors": ["transport"]}
        client = Mock()
        client.interactions.create.side_effect = [search_call(args), search_call(args, "unexpected")]
        with patch.object(service, "execute_function", wraps=service.execute_function) as execute:
            with self.assertRaises(service.ChatError) as caught:
                service.chat("Find areas in 2042 with strong transport.", {}, client)
        self.assertEqual(caught.exception.code, "invalid_model_response")
        execute.assert_called_once()
        self.assertEqual(client.interactions.create.call_count, 2)

    def test_retrying_final_model_response_does_not_repeat_search(self):
        args = {"year": 2042, "constraints": {"transport": {"min": 70}}, "factors": ["transport"]}
        busy = RuntimeError("test-only model busy")
        busy.status_code = 429
        client = Mock()
        client.interactions.create.side_effect = [search_call(args), busy,
                                                 NS(steps=[], output_text="Here are the returned matches.", id="final")]
        with patch.object(service.time, "sleep"), patch.object(service, "execute_function", wraps=service.execute_function) as execute:
            result, _ = service.chat("Find areas in 2042 with strong transport.", {}, client)
        execute.assert_called_once()
        self.assertTrue(result["data"][0]["result"]["matches"])
        self.assertEqual(client.interactions.create.call_args_list[1].kwargs, client.interactions.create.call_args_list[2].kwargs)


if __name__ == "__main__":
    unittest.main()

