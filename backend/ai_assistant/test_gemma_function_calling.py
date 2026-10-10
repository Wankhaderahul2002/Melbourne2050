"""Opt-in model smoke test; historical module name retained for existing commands.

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
TOKEN_FIELDS = ("total_input_tokens", "total_output_tokens", "total_thought_tokens",
                "total_cached_tokens", "total_tool_use_tokens", "total_tokens")


class RecordedClient:
    """Observe native SDK steps; never parse model text into function calls."""

    def __init__(self, client, request_spacing=0, last_finished=None):
        self.client = client
        self.request_spacing = request_spacing
        self.last_finished = last_finished if last_finished is not None else [None]
        self.requests = []
        self.calls = []
        self.errors = []
        self.usage = []
        self.started_at = time.monotonic()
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
        usage = getattr(response, "usage", None)
        if usage is not None and callable(getattr(usage, "model_dump", None)):
            usage = usage.model_dump(mode="json", exclude_none=True)
        elif usage is not None and not isinstance(usage, dict):
            usage = {key: getattr(usage, key) for key in TOKEN_FIELDS if getattr(usage, key, None) is not None}
        self.usage.append({"model": kwargs.get("model"), "usage": usage})
        return response

    def metrics(self):
        """Count observed attempts; never estimate usage for missing/failed responses."""
        totals = {}
        for field in TOKEN_FIELDS:
            counts = [item["usage"].get(field) for item in self.usage if item["usage"] is not None]
            known = [count for count in counts if type(count) is int]
            totals[field] = sum(known) if known else None
        return {
            "http_429_count": sum(error["status"] == 429 for error in self.errors),
            "http_503_count": sum(error["status"] == 503 for error in self.errors),
            "model_interactions": len(self.requests), "successful_interactions": len(self.usage),
            "models_attempted": [request.get("model") for request in self.requests],
            "models_succeeded": [item["model"] for item in self.usage],
            "tools_sent": [[tool["name"] for tool in request["tools"]] for request in self.requests],
            "tool_result_bytes": [sum(len(part["text"].encode("utf-8"))
                                      for item in request["input"] for part in item.get("result", []))
                                  for request in self.requests if isinstance(request["input"], list)],
            "usage": self.usage, "reported_usage_totals": totals,
            "usage_scope": "Returned responses only; failed attempts or missing usage are not estimated.",
            "elapsed_seconds": round(time.monotonic() - self.started_at, 3),
            "sdk_errors": self.errors,
        }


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
        chosen = next((row for row in result["matches"] if row["area"] == "Clayton - Central"), None)
        check(chosen is not None, "Clayton - Central is not among the returned candidates.")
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
    report.update(status="passed", **recorded.metrics())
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
        with fixture_data(), patch.dict(os.environ, {"GEMINI_MODEL": "gemini-3.5-flash-lite"}):
            result = run_scenario(scenario, recorded)
        for request in recorded.requests:
            self.assertEqual(request["model"], "gemini-3.5-flash-lite")
            self.assertLess(len(request["tools"]), len(service.TOOLS))
            self.assertIn(SCENARIOS[scenario][1], {tool["name"] for tool in request["tools"]})
            self.assertEqual(request["system_instruction"], service.SYSTEM_PROMPT)
            self.assertEqual(request["timeout"], 90)
            self.assertNotIn("thinking_level", request.get("generation_config", {}))
            if scenario == "recommend":
                self.assertEqual({tool["name"] for tool in request["tools"]},
                                 {"recommend_areas", "get_data_metadata", "get_ui_state"})
        for request in recorded.requests:
            if isinstance(request["input"], list):
                for item in request["input"]:
                    compact = json.loads(item["result"][0]["text"])
                    self.assertNotIn('"rationale"', json.dumps(compact))
                    self.assertNotIn('"methodology"', json.dumps(compact))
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


class SmokeMetricsTests(unittest.TestCase):
    def test_counts_attempts_errors_bytes_and_only_reported_usage(self):
        errors = []
        for status in (429, 503):
            error = RuntimeError("test-only SDK error")
            error.status_code = status
            errors.append(error)
        client = Mock()
        response = SimpleNamespace(steps=[], usage=SimpleNamespace(
            total_input_tokens=10, total_output_tokens=4, total_tokens=14,
        ))
        client.interactions.create.side_effect = [*errors, response, SimpleNamespace(steps=[], usage=None)]
        with patch.object(time, "monotonic", return_value=100):
            recorded = RecordedClient(client)
        request = {"model": "gemini-3.5-flash-lite", "tools": [],
                   "input": [{"type": "function_result", "result": [{"type": "text", "text": "\u00e9"}]}]}
        for _ in errors:
            with self.assertRaises(RuntimeError):
                recorded.create(**request)
        recorded.create(**request)
        recorded.create(**request)
        with patch.object(time, "monotonic", return_value=102.5):
            metrics = recorded.metrics()
        self.assertEqual(metrics["http_429_count"], 1)
        self.assertEqual(metrics["http_503_count"], 1)
        self.assertEqual(metrics["model_interactions"], 4)
        self.assertEqual(metrics["successful_interactions"], 2)
        self.assertEqual(metrics["tool_result_bytes"], [2, 2, 2, 2])
        self.assertEqual(metrics["reported_usage_totals"]["total_input_tokens"], 10)
        self.assertEqual(metrics["reported_usage_totals"]["total_output_tokens"], 4)
        self.assertIsNone(metrics["reported_usage_totals"]["total_thought_tokens"])
        self.assertIsNone(metrics["usage"][1]["usage"])
        self.assertEqual(metrics["elapsed_seconds"], 2.5)

    def test_serializes_sdk_usage_without_inventing_missing_counts(self):
        usage = Mock()
        usage.model_dump.return_value = {"total_input_tokens": 0, "input_tokens_by_modality": []}
        client = Mock()
        client.interactions.create.return_value = SimpleNamespace(steps=[], usage=usage)
        recorded = RecordedClient(client)
        recorded.create(model="gemini-3.5-flash-lite", tools=[], input="hello")
        usage.model_dump.assert_called_once_with(mode="json", exclude_none=True)
        metrics = recorded.metrics()
        self.assertEqual(metrics["reported_usage_totals"]["total_input_tokens"], 0)
        self.assertIsNone(metrics["reported_usage_totals"]["total_output_tokens"])
        self.assertEqual(metrics["usage"][0]["usage"], usage.model_dump.return_value)

    def test_all_scenarios_are_reported_even_after_a_failure(self):
        import sys
        from contextlib import nullcontext
        client = Mock()

        def run(name, recorded):
            if name == "area":
                raise AssertionError("test-only failure")
            return {"scenario": name, "status": "passed", **recorded.metrics()}

        with patch.object(sys, "argv", [__file__, "--live", "--data-source", "fixture", "--scenario", "all", "--request-spacing", "5"]), patch.dict(
            sys.modules, {"ai_assistant.gemini_client": SimpleNamespace(client=client)}
        ), patch(__name__ + ".fixture_data", return_value=nullcontext()), patch(
            __name__ + ".run_scenario", side_effect=run
        ) as run_mock, redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(), 1)
        self.assertEqual([call.args[0] for call in run_mock.call_args_list], list(SCENARIOS))
        self.assertIn('"summary"', output.getvalue())
        self.assertIn('"status": "failed"', output.getvalue())
        client.close.assert_called_once()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Allow real model API requests using the existing configured key.")
    parser.add_argument("--data-source", choices=("fixture", "rds"), required=True)
    parser.add_argument("--scenario", choices=(*SCENARIOS, "all"), nargs="+", default=["all"])
    parser.add_argument("--model", help="Process-only GEMINI_MODEL override; no .env changes.")
    parser.add_argument("--request-spacing", type=float, default=0,
                        help="Test-only seconds between attempts: 5 for Flash-Lite's 15 RPM quota; 65 for Gemma token quotas.")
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
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    print(f"MODEL: {model}\nDATA SOURCE: {args.data_source}", flush=True)
    if args.data_source == "fixture":
        print("Synthetic test-only rows; these are not Melbourne 2050 project results.", flush=True)
    try:
        last_finished = [None]
        reports = []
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
                    report = {"scenario": name, "status": "failed", "reason": str(exc),
                              "native_function_calls": recorded.calls, **recorded.metrics()}
                report["primary_model_only"] = bool(report["models_attempted"]) and all(attempt == model for attempt in report["models_attempted"])
                reports.append(report)
                print(json.dumps(report, indent=2, allow_nan=False), flush=True)
                print(f"{report['status'].upper()}: {name}. Review prose against evidence; check models_succeeded for fallback.", flush=True)
        print(json.dumps({"summary": [{key: report[key] for key in (
            "scenario", "status", "primary_model_only", "http_429_count", "http_503_count",
            "model_interactions", "reported_usage_totals", "elapsed_seconds",
        )} for report in reports]}, indent=2), flush=True)
    finally:
        client.close()
    return int(any(report["status"] == "failed" for report in reports))


if __name__ == "__main__":
    raise SystemExit(main())
