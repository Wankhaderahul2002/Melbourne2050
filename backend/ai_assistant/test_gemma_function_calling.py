"""Opt-in Gemma smoke test through the chat service and existing dispatcher.

Local live model / synthetic SQL rows:
    python -m ai_assistant.test_gemma_function_calling --live --data-source fixture
EC2 live model / existing Django RDS connection:
    python -m ai_assistant.test_gemma_function_calling --live --data-source rds
Importing this module never connects to Gemini or RDS.
"""

import argparse
from contextlib import contextmanager, redirect_stdout
import io
import json
import os
import time
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from . import service

SCENARIOS = {
    "area": ("What do Clayton - Central's factor positions in 2042 tell us?", "get_area_scores"),
    "compare": ("Compare Clayton - Central and Clayton (North) - Notting Hill in 2042.", "compare_areas"),
    "recommend": ("Recommend three areas in 2042 with priorities of 5 for transport, 3 for healthcare and 2 for green space.", "recommend_areas"),
    "ambiguity": ("What do Clayton's factor positions in 2042 tell us?", "get_area_scores"),
}


class RecordedClient:
    """Observe native SDK steps; never parse model text into function calls."""

    def __init__(self, client, request_spacing=0, last_finished=None):
        self.client = client
        self.request_spacing = request_spacing
        self.last_finished = last_finished if last_finished is not None else [None]
        self.requests = []
        self.calls = []
        self.errors = []
        self.interactions = SimpleNamespace(create=self.create)

    def create(self, **kwargs):
        # Optional live-test pacing for account quota; production retries are unchanged.
        if self.request_spacing and self.last_finished[0] is not None:
            delay = self.request_spacing - (time.monotonic() - self.last_finished[0])
            if delay > 0:
                time.sleep(delay)
        self.requests.append(kwargs)
        try:
            response = self.client.interactions.create(**kwargs)
        except Exception as exc:
            key = os.getenv("GEMINI_API_KEY")
            message = str(getattr(exc, "message", "") or "")
            self.errors.append({"type": type(exc).__name__, "model": kwargs.get("model"),
                                "status": getattr(exc, "status_code", getattr(exc, "code", None)),
                                "message": message.replace(key, "[redacted]") if key else message})
            raise
        finally:
            self.last_finished[0] = time.monotonic()
        self.calls.extend({"name": step.name, "arguments": step.arguments, "call_id": step.id}
                          for step in (getattr(response, "steps", None) or [])
                          if step.type == "function_call")
        return response


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def evidence(response, function):
    check(set(response) == {"message", "actions", "data"}, "Public response envelope changed.")
    check(bool(response["message"].strip()), "No final natural-language response.")
    json.dumps(response, allow_nan=False)
    results = response["data"] or []
    check(not any("error" in item["result"] for item in results), "A backend tool returned an error; inspect evidence.")
    matches = [item["result"] for item in results if item["function"] == function]
    check(bool(matches), f"Expected native {function} evidence was not returned.")
    return matches[-1]


def run_scenario(name, recorded):
    prompt, expected = SCENARIOS[name]
    response, state = service.chat(prompt, client=recorded)
    result = evidence(response, expected)
    check(any(call["name"] == expected for call in recorded.calls), f"No native function_call step for {expected}.")
    check(any(isinstance(request["input"], list) and any(
        item.get("type") == "function_result" and item.get("name") == expected
        and any(call["call_id"] == item["call_id"] for call in recorded.calls)
        for item in request["input"]) for request in recorded.requests), "Function result was not submitted to the model.")
    report = {"scenario": name, "question": prompt, "response": response}
    if name == "ambiguity":
        check(result.get("status") == "ambiguous" and len(result["matches"]) > 1,
              "Expected structured area ambiguity, not a guessed area.")
        check(state.get("area_clarification") == result and response["message"] == result["message"],
              "Clarification state/question was not preserved.")
        check(not response["actions"], "An ambiguous request must not select an area.")
        # A deliberate test-user choice resumes the original request in the same state.
        chosen = next((row for row in result["matches"] if row["area"] == "Clayton - Central"), result["matches"][0])
        followup, state = service.chat(chosen["sa2_code"], state, recorded)
        profile = evidence(followup, "get_area_scores")
        check(profile.get("sa2_code") == chosen["sa2_code"], "Clarification did not use the selected canonical area.")
        check("area_clarification" not in state, "Clarification remained pending after selection.")
        report.update(selection=chosen, followup=followup)
    else:
        check(result.get("status") not in ("ambiguous", "not_found", "methodology_unavailable"),
              "Requested data was not available; this is not evidence of model incompatibility.")
        if name == "area":
            check(result.get("overall_score") is None and bool(result.get("factors")), "Area evidence was incomplete.")
        elif name == "compare":
            check(len(result.get("areas", [])) == 2, "Comparison did not return two areas.")
        elif name == "recommend":
            check(bool(result.get("recommendations")), "No eligible recommendations; inspect data coverage.")
            check(result.get("weights_used") == {"transport": 5, "healthcare": 3, "green_space": 2},
                  "Model did not preserve the requested priorities.")
    report["native_function_calls"] = recorded.calls
    report["models_attempted"] = [request.get("model") for request in recorded.requests]
    report["tools_sent"] = [[tool["name"] for tool in request["tools"]] for request in recorded.requests]
    report["tool_result_bytes"] = [sum(
        len(part["text"].encode("utf-8")) for item in request["input"] for part in item.get("result", [])
    ) for request in recorded.requests if isinstance(request["input"], list)]
    return report


@contextmanager
def fixture_data():
    """Reuse the existing SQL fixture; production functions/dispatcher still run."""
    from .test_function_framework import QueryIntegrationTests
    fixture = QueryIntegrationTests()
    try:
        fixture.setUp()
        fixture.db.execute("UPDATE suburb SET name=?, short_name=? WHERE suburb_id=1",
                           ("Clayton - Central", "Clayton Central"))
        fixture.db.execute("UPDATE suburb SET name=?, short_name=? WHERE suburb_id=2",
                           ("Clayton (North) - Notting Hill", "Clayton North"))
        yield
    finally:
        fixture.doCleanups()


class GemmaFlowTests(unittest.TestCase):
    """Offline contracts; model responses are mocked, SQL/tool execution is real."""

    @staticmethod
    def response(name=None, arguments=None, interaction_id="response-1"):
        calls = [SimpleNamespace(type="function_call", name=name, arguments=arguments, id=interaction_id + "-call")] if name else []
        return SimpleNamespace(id=interaction_id, steps=calls, output_text="Test-only explanation of returned positions.")

    def run_mock(self, scenario, responses):
        client = Mock()
        client.interactions.create.side_effect = responses
        recorded = RecordedClient(client)
        with fixture_data(), patch.dict(os.environ, {"GEMINI_MODEL": "gemma-4-31b-it"}):
            result = run_scenario(scenario, recorded)
        for request in recorded.requests:
            self.assertEqual(request["model"], "gemma-4-31b-it")
            self.assertLess(len(request["tools"]), len(service.TOOLS))
            self.assertIn(SCENARIOS[scenario][1], {tool["name"] for tool in request["tools"]})
            self.assertEqual(request["system_instruction"], service.SYSTEM_PROMPT)
            self.assertEqual(request["timeout"], 90)
        self.assertTrue(all("previous_interaction_id" in request for request in recorded.requests[1:]))
        return result

    def test_area_native_call_dispatch_and_function_result(self):
        report = self.run_mock("area", [self.response("get_area_scores", {"area": "Clayton - Central", "year": 2042}), self.response()])
        profile = report["response"]["data"][0]["result"]
        self.assertEqual(profile["sa2_code"], "100000001")
        self.assertIsNone(profile["overall_score"])
        self.assertTrue(profile["data_quality"]["any_extrapolated"])

    def test_compare_uses_existing_handler(self):
        self.run_mock("compare", [self.response("compare_areas", {
            "areas": ["Clayton - Central", "Clayton (North) - Notting Hill"], "year": 2042}), self.response()])

    def test_recommend_uses_existing_backend_scores(self):
        report = self.run_mock("recommend", [self.response("recommend_areas", {
            "year": 2042, "weights": {"transport": 5, "healthcare": 3, "green_space": 2}, "limit": 3}), self.response()])
        self.assertEqual(len(report["response"]["data"][0]["result"]["recommendations"]), 3)

    def test_ambiguity_and_selected_sa2_followup(self):
        report = self.run_mock("ambiguity", [
            self.response("get_area_scores", {"area": "Clayton", "year": 2042}, "ambiguous"),
            self.response(interaction_id="clarification"),
            self.response("get_area_scores", {"area": "Clayton", "year": 2042}, "selected"),
            self.response(interaction_id="final"),
        ])
        self.assertEqual(report["response"]["data"][0]["result"]["status"], "ambiguous")
        self.assertEqual(report["followup"]["data"][0]["result"]["sa2_code"], report["selection"]["sa2_code"])

    def test_text_without_native_steps_is_not_accepted_as_a_tool_call(self):
        with self.assertRaisesRegex(AssertionError, "Expected native get_area_scores"):
            self.run_mock("area", [self.response()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Allow real model API requests using the existing configured key.")
    parser.add_argument("--data-source", choices=("fixture", "rds"), required=True)
    parser.add_argument("--scenario", choices=(*SCENARIOS, "all"), nargs="+", default=["all"])
    parser.add_argument("--model", help="Process-only GEMINI_MODEL override; no .env changes.")
    parser.add_argument("--request-spacing", type=float, default=0,
                        help="Test-only seconds between completed API attempts; 65 helps with free-tier token quotas.")
    args = parser.parse_args()
    if not args.live:
        parser.error("Pass --live to authorise real model API requests; use unittest for offline checks.")
    if not 0 <= args.request_spacing <= 300:
        parser.error("--request-spacing must be between 0 and 300 seconds.")
    if args.model:
        os.environ["GEMINI_MODEL"] = args.model
    if args.data_source == "rds":
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
        import django
        django.setup()
    from .gemini_client import client
    from contextlib import nullcontext
    model = os.getenv("GEMINI_MODEL", "gemma-4-31b-it")
    print(f"MODEL: {model}\nDATA SOURCE: {args.data_source}", flush=True)
    if args.data_source == "fixture":
        print("Synthetic test-only rows; these are not Melbourne 2050 project results.", flush=True)
    try:
        last_finished = [None]
        with fixture_data() if args.data_source == "fixture" else nullcontext():
            for name in SCENARIOS if "all" in args.scenario else dict.fromkeys(args.scenario):
                recorded = RecordedClient(client, args.request_spacing, last_finished)
                print(f"START: {name}", flush=True)
                try:
                    # The service's existing debug prints can contain raw SDK details.
                    # Report only explicitly captured diagnostics, without credentials.
                    with redirect_stdout(io.StringIO()):
                        report = run_scenario(name, recorded)
                except (service.ChatError, AssertionError) as exc:
                    print(json.dumps({"scenario": name, "status": "failed", "reason": str(exc),
                                      "sdk_errors": recorded.errors, "native_function_calls": recorded.calls,
                                      "models_attempted": [request.get("model") for request in recorded.requests]}, indent=2), flush=True)
                    print("No JSON router was attempted; model attempts are listed above.", flush=True)
                    return 1
                print(json.dumps(report, indent=2, allow_nan=False), flush=True)
                print(f"PASS: {name}. Review the final prose against the returned evidence for grounding.", flush=True)
    finally:
        client.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
