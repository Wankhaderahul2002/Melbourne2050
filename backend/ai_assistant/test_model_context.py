"""Offline tool-selection and LLM-evidence regressions; no model or RDS calls."""

from copy import deepcopy
import json
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, patch

from . import service
from .model_context import compact_result, select_tools, wants_methodology
from .tools import TOOLS
from .test_gemma_function_calling import fixture_data


def response(name=None, arguments=None, ident="test"):
    calls = [] if name is None else [NS(type="function_call", name=name, arguments=arguments or {}, id=ident + "-call")]
    return NS(steps=calls, output_text="Test-only explanation.", id=ident)


class SelectionTests(unittest.TestCase):
    def names(self, message, state=None, **kwargs):
        return {tool["name"] for tool in select_tools(message, state or {}, **kwargs)}

    def test_request_intents_use_small_subsets_of_unchanged_schemas(self):
        cases = [
            ("What do Clayton's factor positions in 2042 tell us?", "get_area_scores"),
            ("Compare Clayton - Central and Clayton South in 2042", "compare_areas"),
            ("Clayton versus Box Hill in 2042", "compare_areas"),
            ("Recommend three suburbs with transport priority 5", "recommend_areas"),
            ("Where should I live?", "recommend_areas"),
            ("Find places similar to Clayton", "find_similar_areas"),
            ("Housing above 70 and healthcare at least 50", "search_areas"),
            ("Highest transport positions in 2042", "get_top_areas"),
            ("Show the top five areas for transport", "show_top_areas"),
            ("How has Clayton changed over time?", "get_area_timeseries"),
            ("Which suburbs increased most from 2026 to 2042?", "get_change_rankings"),
            ("What years are supported?", "get_data_metadata"),
            ("What area is selected?", "get_ui_state"),
            ("Open Clayton", "select_area"),
            ("Set the year to 2042", "set_year"),
            ("Change the year to 2042", "set_year"),
            ("Hide schools", "set_active_factors"),
            ("Reset the map", "reset_view"),
        ]
        original = deepcopy(TOOLS)
        for message, expected in cases:
            with self.subTest(message=message):
                chosen = select_tools(message, {})
                self.assertIn(expected, {tool["name"] for tool in chosen})
                self.assertLessEqual(len(chosen), 4)
                self.assertTrue(all(any(tool is declaration for declaration in TOOLS) for tool in chosen))
        self.assertEqual(TOOLS, original)
        self.assertEqual(self.names("Hello"), set())
        self.assertEqual(self.names("Tell me about Clayton"), {"get_area_scores", "get_data_metadata", "get_ui_state"})

    def test_explanations_do_not_select_ui_actions_or_replace_preference_ranking(self):
        self.assertEqual(self.names("Show me how housing changed in Clayton"),
                         {"get_area_timeseries", "get_data_metadata", "get_ui_state"})
        self.assertNotIn("get_area_timeseries", self.names("Change the year to 2042"))
        self.assertNotIn("get_top_areas", self.names("Recommend the top five areas for housing"))

    def test_compound_request_keeps_all_required_actions(self):
        chosen = self.names("Show me Clayton in 2042 with only housing and schools")
        self.assertTrue({"select_area", "set_year", "set_active_factors", "get_ui_state"} <= chosen)
        chosen = self.names("Compare Clayton and Box Hill and open Clayton on the map")
        self.assertTrue({"compare_areas", "select_area"} <= chosen)
        self.assertNotIn("reset_view", chosen)

    def test_followups_resume_previous_intent_and_new_requests_replace_it(self):
        state = {"model_tool_context": {"tools": ["compare_areas", "get_data_metadata", "get_ui_state"]}}
        for message in ("What about 2052?", "2052", "And housing?", "100000001"):
            with self.subTest(message=message):
                self.assertIn("compare_areas", self.names(message, state))
                self.assertNotIn("get_area_scores", self.names(message, state))
        self.assertIn("compare_areas", self.names("Clayton - Central", state, resume=True))
        self.assertNotIn("compare_areas", self.names("Reset the map", state))
        self.assertNotIn("compare_areas", self.names("Tell me about Box Hill", state))
        self.assertNotIn("compare_areas", self.names("Recommend areas for healthcare", state))
        self.assertIn("compare_areas", self.names("Explain the methodology", state))
        self.assertEqual(self.names("Thanks", state), set())

    def test_methodology_is_an_explicit_opt_in(self):
        for message in ("Explain the methodology", "What formula is used?", "How was this calculated?",
                        "Where does the data come from?", "What are the data sources?", "Explain the rationale", "Which method is used?"):
            with self.subTest(message=message):
                self.assertTrue(wants_methodology(message))
        for message in ("Why recommend Clayton?", "Explain Clayton's factor positions", "Compare these two areas",
                        "No methodology, just the results", "Compare Clayton and Beta without methodology"):
            self.assertFalse(wants_methodology(message))


class CompactEvidenceTests(unittest.TestCase):
    def run_chat(self, message, function, arguments, *, state=None):
        client = Mock()
        client.interactions.create.side_effect = [response(function, arguments), response(ident="final")]
        result, updated = service.chat(message, state, client)
        request = client.interactions.create.call_args.kwargs
        model_result = json.loads(request["input"][0]["result"][0]["text"])
        return result, updated, model_result, client

    def test_comparison_compacts_only_llm_copy_and_keeps_units_nulls_and_quality(self):
        with fixture_data():
            result, _, model, client = self.run_chat("Compare Alpha - East and Alpha - West in 2042", "compare_areas",
                                                   {"areas": ["100000001", "100000002"], "year": 2042})
        public = result["data"][0]["result"]
        self.assertLess(len(json.dumps(model)), len(json.dumps(public)))
        for full, compact in zip(public["areas"], model["areas"]):
            self.assertEqual(compact["data_quality"], full["data_quality"])
            self.assertEqual(compact["sa2_code"], full["sa2_code"])
            self.assertEqual(compact["value_semantics"], "neutral_position")
            self.assertIsNone(compact["overall_score"])
            for code, value in full["factors"].items():
                self.assertIn("rationale", value)
                self.assertNotIn("rationale", compact["factors"][code])
                for key in ("position", "unit", "availability", "position_meaning", "baseline_mode"):
                    self.assertEqual(compact["factors"][code][key], value[key])
        names = {tool["name"] for tool in client.interactions.create.call_args_list[0].kwargs["tools"]}
        self.assertEqual(names, {"compare_areas", "get_data_metadata", "get_ui_state"})

    def test_recommendations_preserve_backend_ranking_scores_and_warning(self):
        with fixture_data():
            result, _, model, _ = self.run_chat("Recommend three areas in 2042 with housing priority 3",
                                              "recommend_areas", {"year": 2042, "weights": {"housing": 3}, "limit": 3})
        public = result["data"][0]["result"]
        self.assertIn("methodology", public)
        self.assertNotIn("methodology", model)
        self.assertEqual(model["warning"], public["warning"])
        self.assertEqual(model["weights_used"], public["weights_used"])
        self.assertEqual(model["excluded_incomplete_count"], public["excluded_incomplete_count"])
        self.assertEqual([(p["sa2_code"], p["recommendation_score"], p["rank"]) for p in model["recommendations"]],
                         [(p["sa2_code"], p["recommendation_score"], p["rank"]) for p in public["recommendations"]])

    def test_explicit_methodology_is_preserved_without_mutation(self):
        with fixture_data():
            result, _, model, _ = self.run_chat("Recommend areas and explain the calculation methodology",
                                              "recommend_areas", {"year": 2042, "weights": {"housing": 3}})
        self.assertEqual(model, result["data"][0]["result"])
        self.assertIn("methodology", model)
        original = deepcopy(model)
        compact_result("recommend_areas", model)
        self.assertEqual(model, original)

    def test_null_zero_errors_and_all_ambiguity_candidates_survive(self):
        result = {"area": "Test", "overall_score": None, "value_semantics": "neutral_position",
                  "factors": {"housing": {"position": 0, "raw_value": None, "availability": "available"},
                              "transport": {"position": None, "availability": "insufficient_data"}},
                  "data_quality": {"any_extrapolated": True, "any_estimated": False, "factors_missing": "transport"}}
        self.assertEqual(compact_result("get_area_scores", result), result)
        for result in ({"error": {"code": "data_unavailable", "message": "Unavailable"}},
                       {"status": "ambiguous", "query": "Clayton", "matches": [{"area": f"Clayton {i}", "sa2_code": str(i)} for i in range(20)], "message": "Choose an area"},
                       {"status": "not_found", "query": "Unknown", "matches": []},
                       {"status": "methodology_unavailable", "reason": "Choose a factor", "areas": []}):
            self.assertEqual(compact_result("get_area_scores", result), result)

    def test_metadata_is_scoped_but_explicit_sections_are_retained(self):
        result = {"available_years": [2042], "available_factors": ["housing"],
                  "areas": [{"name": "Test"}], "methodology": {"formula": "long explanation"},
                  "factor_definitions": [{"code": "housing", "unit": "AUD/week", "rationale": "long explanation"}]}
        compact = compact_result("get_data_metadata", result, message="What years are supported?")
        self.assertEqual(compact, {"available_years": [2042], "available_factors": ["housing"]})
        explicit = compact_result("get_data_metadata", result, arguments={"query_type": "areas"})
        self.assertEqual(explicit["areas"], result["areas"])
        self.assertNotIn("rationale", json.dumps(explicit))
        self.assertEqual(compact_result("get_data_metadata", result, include_methodology=True), result)

    def test_single_factor_timeseries_has_one_copy_of_each_observation(self):
        with fixture_data():
            result, _, model, _ = self.run_chat("How has housing in Alpha - East changed over time?",
                                              "get_area_timeseries", {"area": "100000001", "factor": "housing"})
        public = result["data"][0]["result"]
        for full, compact in zip(public["series"], model["series"]):
            self.assertIn("factors", full)
            self.assertNotIn("factors", compact)
            for key in ("year", "position", "raw_value", "unit", "availability", "data_quality"):
                self.assertEqual(compact[key], full[key])

    def test_similarity_thresholds_and_change_evidence_retain_interpretation(self):
        from .functions import find_similar_areas, search_areas, get_change_rankings
        with fixture_data():
            similar = find_similar_areas("100000001", 2042, factors=["housing"])
            search = search_areas(2042, {"housing": {"min": 0}}, factors=["housing"])
            changes = get_change_rankings(2026, 2042, "housing", direction="increase")
        compact = compact_result("find_similar_areas", similar)
        self.assertEqual(compact["metric"], "euclidean")
        self.assertEqual(compact["lower_distance_means"], "more_similar")
        self.assertEqual([row["distance"] for row in compact["similar_areas"]],
                         [row["distance"] for row in similar["similar_areas"]])
        compact = compact_result("search_areas", search)
        self.assertEqual(compact["constraints"], search["constraints"])
        self.assertEqual(len(compact["matches"]), len(search["matches"]))
        compact = compact_result("get_change_rankings", changes)
        self.assertEqual(compact["warning"], changes["warning"])
        self.assertEqual(compact["effective_direction"], changes["effective_direction"])
        for full, compact_row in zip(changes["areas"], compact["areas"]):
            for key in ("position_change", "start_position", "end_position", "data_quality"):
                self.assertEqual(compact_row[key], full[key])

    def test_location_is_available_when_requested_and_ui_actions_are_unchanged(self):
        profile = {"area": "Test", "factors": {"housing": {"position": 0}},
                   "location": {"lga_name": "Test council", "centroid_lat": -37.9}}
        self.assertNotIn("location", compact_result("get_area_scores", profile))
        self.assertEqual(compact_result("get_area_scores", profile, message="Where is this area?")["location"], profile["location"])
        action = {"type": "ui_action", "action": "set_year", "parameters": {"year": 2042}}
        self.assertEqual(compact_result("set_year", action), action)
        self.assertEqual(compact_result("show_top_areas", {"data": profile, "actions": [action]})["actions"], [action])

    def test_greeting_does_not_erase_followup_context(self):
        state = {"model_tool_context": {"tools": ["compare_areas", "get_data_metadata", "get_ui_state"]}}
        client = Mock()
        client.interactions.create.return_value = response()
        _, updated = service.chat("Thanks", state, client)
        self.assertEqual(client.interactions.create.call_args.kwargs["tools"], [])
        self.assertEqual(updated["model_tool_context"], state["model_tool_context"])

    def test_clarification_keeps_comparison_tools_and_opt_in_on_sa2_followup(self):
        with fixture_data():
            first, state, _, _ = self.run_chat("Compare Clayton and Beta in 2042 and explain the methodology", "compare_areas",
                                               {"areas": ["Clayton", "Beta"], "year": 2042})
            self.assertEqual(first["data"][0]["result"]["status"], "ambiguous")
            _, updated, model, client = self.run_chat("100000001", "compare_areas",
                                                     {"areas": ["Clayton", "Beta"], "year": 2042}, state=state)
        self.assertNotIn("area_clarification", updated)
        self.assertIn("rationale", model["areas"][0]["factors"]["housing"])
        for request in client.interactions.create.call_args_list:
            self.assertIn("compare_areas", {tool["name"] for tool in request.kwargs["tools"]})

    def test_retry_and_fallback_reuse_compact_input_without_reexecuting_tools(self):
        client = Mock()
        error = RuntimeError("test-only busy model")
        error.status_code = 503
        client.interactions.create.side_effect = [response("get_area_scores", {"area": "Test", "year": 2042}),
                                                 error, error, error, response(ident="final")]
        payload = {"area": "Test", "factors": {"housing": {"position": 0, "rationale": "long"}}, "overall_score": None}
        with patch.object(service, "execute_function", return_value=payload) as execute, patch.object(service.time, "sleep"), patch.dict(
            service.os.environ, {"GEMINI_MODEL": "gemma-4-31b-it", "GEMINI_FALLBACK_MODEL": "gemma-4-26b-a4b-it"}
        ):
            result, _ = service.chat("What are Test's factor positions in 2042?", client=client)
        execute.assert_called_once()
        self.assertEqual(result["data"][0]["result"], payload)
        followups = [request.kwargs for request in client.interactions.create.call_args_list[1:]]
        self.assertNotIn("rationale", json.dumps(followups[0]["input"]))
        for request in followups:
            self.assertEqual(request["input"], followups[0]["input"])
            self.assertEqual(request["tools"], followups[0]["tools"])
        self.assertEqual(followups[-1]["model"], "gemma-4-26b-a4b-it")


if __name__ == "__main__":
    unittest.main()
