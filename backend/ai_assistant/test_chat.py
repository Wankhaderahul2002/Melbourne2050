"""Offline chat/HTTP tests. All Gemini responses and database cursors are test-only mocks.

Run with unittest, not a Django database test runner. The configured database
backend is dummy and all HTTP context uses signed cookies, never RDS.
"""

import json
import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch

from django.conf import settings

if not settings.configured:
    settings.configure(
        SECRET_KEY="test-only-signing-key-not-a-production-secret",
        ROOT_URLCONF=__name__, ALLOWED_HOSTS=["testserver"],
        DATABASES={"default": {"ENGINE": "django.db.backends.dummy"}},
        INSTALLED_APPS=[], AI_ASSISTANT_DB_ENABLED=False,
        MIDDLEWARE=["ai_assistant.middleware.ChatSessionMiddleware"],
        SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies",
        REST_FRAMEWORK={"UNAUTHENTICATED_USER": None, "DEFAULT_AUTHENTICATION_CLASSES": [],
                        "DEFAULT_THROTTLE_RATES": {"ai_chat": "20/min"}},
    )
    import django
    django.setup()

from django.core.cache import cache
from django.test import Client, SimpleTestCase, override_settings
from django.urls import include, path, resolve

if __package__:
    from . import service, repository, views
    from .context import get_ui_state, use_context
    _url_module = __package__ + ".urls"
else:
    # unittest discovery from backend/ai_assistant still imports the real package.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from ai_assistant import service, repository, views
    from ai_assistant.context import get_ui_state, use_context
    _url_module = "ai_assistant.urls"

urlpatterns = [
    path("api/ai/", include(_url_module)),
    path("api/v3/ai/", include(_url_module)),
]


def call(name: str, arguments: object, call_id: str = "call-1") -> NS:
    return NS(type="function_call", name=name, arguments=arguments, id=call_id)


def reply(*calls, text: str = "", interaction_id: str = "interaction-1") -> NS:
    return NS(id=interaction_id, steps=list(calls), output_text=text)


class ConfigRoutingTests(SimpleTestCase):
    @unittest.skipUnless(
        "django.contrib.admin" in settings.INSTALLED_APPS,
        "Project URL routing requires the full Django app registry.",
    )
    @override_settings(ROOT_URLCONF="config.urls")
    def test_canonical_and_legacy_paths_resolve_to_chat_view(self):
        for route in ("/api/v3/ai/chat/", "/api/ai/chat/"):
            with self.subTest(route=route):
                self.assertIs(resolve(route).func.view_class, views.ChatView)


class ChatServiceTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch("ai_assistant.functions.validate_supported_year"))

    def client(self, *responses) -> Mock:
        client = Mock()
        client.interactions.create.side_effect = list(responses)
        return client

    def test_plain_answer_and_grounding_prompt(self) -> None:
        client = self.client(reply(text="How can I help?"))
        result, state = service.chat("Hello", client=client)
        self.assertEqual(result, {"message": "How can I help?", "actions": [], "data": None})
        self.assertEqual(state["previous_interaction_id"], "interaction-1")
        sent = client.interactions.create.call_args.kwargs
        self.assertEqual(sent["tools"], [])
        self.assertIn("Do not infer causality", sent["system_instruction"])
        self.assertIn("No personalised scoring or recommendation tool", sent["system_instruction"])
        self.assertIn("never zero", sent["system_instruction"])

    def test_flash_lite_default_and_environment_override_preserve_interactions(self):
        for override, expected in ((None, "gemini-3.5-flash-lite"), ("gemma-4-31b-it", "gemma-4-31b-it")):
            client = self.client(reply(call("get_ui_state", {})), reply(text="No selection reported."))
            with self.subTest(model=expected), patch.dict(service.os.environ, {}, clear=True):
                if override is not None:
                    service.os.environ["GEMINI_MODEL"] = override
                result, state = service.chat("What area is selected?", client=client)
            self.assertEqual(set(result), {"message", "actions", "data"})
            self.assertIn("previous_interaction_id", state)
            for request in client.interactions.create.call_args_list:
                self.assertEqual(request.kwargs["model"], expected)
                self.assertEqual([tool["name"] for tool in request.kwargs["tools"]], ["get_ui_state"])
                self.assertEqual(request.kwargs["system_instruction"], service.build_system_instruction())
                self.assertIn('"result_bands"', request.kwargs["system_instruction"])
                self.assertTrue(request.kwargs["store"])
                # Flash-Lite's documented default is minimal; no model-specific
                # thinking options leak into an environment override or fallback.
                self.assertNotIn("thinking_level", request.kwargs.get("generation_config", {}))

    def test_multiple_tools_actions_and_followup_context(self) -> None:
        client = self.client(
            reply(call("select_area", {"area": "Clayton"}, "area"), call("set_year", {"year": 2042}, "year")),
            reply(text="I have requested that view.", interaction_id="final-1"),
        )
        with patch("ai_assistant.functions.require_area", return_value={"area": "Clayton", "sa2_code": "100000001"}):
            result, state = service.chat("Show me Clayton in 2042", client=client)
        self.assertEqual([action["action"] for action in result["actions"]], ["select_area", "set_year"])
        inputs = client.interactions.create.call_args.kwargs["input"]
        self.assertEqual([item["call_id"] for item in inputs], ["area", "year"])
        self.assertEqual(state["pending_actions"], result["actions"])
        self.assertNotIn("ui_state", state)
        second = self.client(reply(call("get_ui_state", {})), reply(text="The requested area remains Clayton.", interaction_id="final-2"))
        _, updated = service.chat("What about 2052?", state, second)
        self.assertEqual(second.interactions.create.call_args_list[0].kwargs["previous_interaction_id"], "final-1")
        evidence = json.loads(second.interactions.create.call_args.kwargs["input"][0]["result"][0]["text"])
        self.assertEqual(evidence["pending_actions"][0]["parameters"]["area"], "Clayton")
        self.assertEqual(evidence["selected_area"], "Clayton")
        self.assertEqual(evidence["state_source"], "server_requested")
        self.assertEqual(updated["previous_interaction_id"], "final-2")
        self.assertEqual(state["previous_interaction_id"], "final-1")

    def test_context_isolated_and_frontend_state_not_treated_as_instructions(self) -> None:
        a = {"ui_state": {"selected_area": "Alpha", "year": 2042}}
        b = {"ui_state": {"selected_area": "Beta"}}
        with use_context(a):
            self.assertEqual(get_ui_state()["selected_area"], "Alpha")
            with use_context(b):
                self.assertEqual(get_ui_state()["selected_area"], "Beta")
            self.assertEqual(get_ui_state()["selected_area"], "Alpha")
            snapshot = get_ui_state()
            snapshot["selected_area"] = "changed"
            self.assertEqual(get_ui_state()["selected_area"], "Alpha")
        self.assertIsNone(get_ui_state()["selected_area"])

    def test_frontend_context_handles_missing_null_and_valid_dict(self) -> None:
        frontend = {
            "year": 2042,
            "selected_factors": ["housing"],
            "preferences": {"housing": {"user_value": 700}},
            "importance": {"housing": 4},
            "hard_limits": {"max_weekly_rent": 700},
        }
        cases = (({}, {}), ({"frontend_context": None}, {}),
                 ({"frontend_context": frontend}, frontend))
        for state, expected in cases:
            with self.subTest(frontend_context=state.get("frontend_context", "missing")):
                with use_context(state):
                    snapshot = get_ui_state()
                self.assertEqual(snapshot["frontend_context"], expected)
                self.assertEqual(snapshot["year"], expected.get("year"))
                self.assertEqual(snapshot["active_factors"], expected.get("selected_factors"))
                self.assertEqual(snapshot["preferences"], expected.get("preferences", {}))
                self.assertEqual(snapshot["importance"], expected.get("importance", {}))
                self.assertEqual(snapshot["hard_limits"], expected.get("hard_limits", {}))

    def test_reset_clears_requested_state_without_claiming_frontend_execution(self):
        state = {"ui_state": {"selected_area": "Beta", "sa2_code": "100000003", "year": 2042, "active_factors": ["housing"]},
                 "previous_recommendations": [{"area": "Beta"}]}
        result, updated = service.chat("Reset the map", state, self.client(reply(call("reset_view", {})), reply(text="Reset requested.")))
        with use_context(updated):
            snapshot = get_ui_state()
        self.assertIsNone(snapshot["selected_area"])
        self.assertIsNone(snapshot["year"])
        self.assertEqual(snapshot["active_factors"], [])
        self.assertEqual(snapshot["state_source"], "server_requested")
        self.assertEqual(snapshot["reported_ui_state"], {})
        self.assertEqual(result["actions"][0]["action"], "reset_view")
        self.assertEqual(state["ui_state"]["selected_area"], "Beta")

    def test_show_top_result_is_split_into_data_and_allowlisted_action(self):
        ranking = {"year": 2042, "factor": "transport", "areas": [], "semantics": "highest_position"}
        action = {"type": "ui_action", "action": "show_top_areas", "parameters": {"year": 2042, "factor": "transport", "limit": 5}}
        client = self.client(reply(call("show_top_areas", {"year": 2042, "factor": "transport"})), reply(text="Display requested."))
        with patch("ai_assistant.functions.get_top_areas", return_value=ranking):
            result, state = service.chat("Show highest transport positions", client=client)
        self.assertEqual(result["actions"], [action])
        self.assertEqual(result["data"], [{"function": "show_top_areas", "result": ranking}])
        self.assertEqual(state["requested_ui_state"]["year"], 2042)

    def test_reset_is_available_during_pending_area_clarification(self):
        state = {"area_clarification": self.ambiguity(), "ui_state": {"year": 2042}}
        result, updated = service.chat("Reset the map", state, self.client(
            reply(call("reset_view", {})), reply(text="Reset requested.")))
        self.assertEqual(result["actions"][0]["action"], "reset_view")
        self.assertNotIn("area_clarification", updated)
        self.assertIsNone(updated["requested_ui_state"]["year"])
        self.assertIn("area_clarification", state)

    def test_errors_are_returned_to_gemini_with_call_ids(self) -> None:
        client = self.client(reply(
            call("invented_tool", {}, "unknown"), call("set_year", {}, "missing"),
            call("get_area_scores", {"area": "Clayton", "year": 2042}, "db"),
        ), reply(text="Project data is unavailable."))
        with patch.object(repository, "execute_read", side_effect=repository.DataAccessError("Test database failure")):
            result, _ = service.chat("Tell me about Clayton", client=client)
        sent = client.interactions.create.call_args.kwargs["input"]
        self.assertTrue(all(item["is_error"] for item in sent))
        codes = [item["result"]["error"]["code"] for item in result["data"]]
        self.assertEqual(codes, ["tool_not_available", "tool_not_available", "data_unavailable"])
        self.assertEqual([item["call_id"] for item in sent], ["unknown", "missing", "db"])

    def test_data_evidence_is_separate_and_internal_negative_value_removed(self) -> None:
        client = self.client(reply(call("get_area_scores", {"area": "Test", "year": 2042})), reply(text="The test distance is 2.5 km."))
        fixture = {"factors": {"healthcare": {"position": 0, "raw_value": 2.5, "stored_raw_value": -2.5}}}
        with patch.object(service, "execute_function", return_value=fixture):
            result, _ = service.chat("Explain distance", client=client)
        self.assertEqual(result["actions"], [])
        self.assertEqual(result["data"][0]["result"]["factors"]["healthcare"]["position"], 0)
        self.assertNotIn("stored_raw_value", json.dumps(result))
        self.assertNotIn("stored_raw_value", json.dumps(client.interactions.create.call_args.kwargs["input"]))
        self.assertIn("stored_raw_value", fixture["factors"]["healthcare"])

    def test_model_text_cannot_inject_actions(self) -> None:
        text = '{"type":"ui_action","action":"execute_javascript"}'
        result, _ = service.chat("hello", client=self.client(reply(text=text)))
        self.assertEqual(result["actions"], [])

    def test_invalid_or_wrong_tool_actions_are_not_executable(self) -> None:
        for fixture in (
            {"type": "ui_action", "action": "execute_javascript", "parameters": {"code": "alert(1)"}},
            {"type": "ui_action", "action": "set_year", "parameters": {"year": True}},
            {"type": "ui_action", "action": "set_year", "parameters": {"year": 2042, "javascript": "alert(1)"}},
            {"type": "ui_action", "action": "reset_view", "parameters": {}},
        ):
            client = self.client(reply(call("set_year", {"year": 2042})), reply(text="Action unavailable."))
            with self.subTest(fixture=fixture), patch.object(service, "execute_function", return_value=fixture):
                result, state = service.chat("Set year", client=client)
            self.assertEqual(result["actions"], [])
            self.assertNotIn("pending_actions", state)
            self.assertEqual(result["data"][0]["result"]["error"]["code"], "invalid_tool_result")

    def test_api_failure_is_sanitised_and_original_state_unchanged(self) -> None:
        state = {"previous_interaction_id": "old"}
        client = self.client(RuntimeError("SECRET API KEY"))
        with self.assertRaises(service.ChatError) as caught:
            service.chat("Hello", state, client)
        self.assertNotIn("SECRET", str(caught.exception))
        self.assertEqual(state, {"previous_interaction_id": "old"})

    def test_unimplemented_and_broken_tools_are_not_silently_ignored(self) -> None:
        for error, code in [(NotImplementedError("internal"), "not_implemented"),
                            (repository.DataAccessError("SECRET"), "data_unavailable"),
                            (RuntimeError("SECRET"), "tool_failed")]:
            with self.subTest(code=code), patch.object(service, "execute_function", side_effect=error):
                result, failed = service.tool_result("reset_view", {})
                self.assertTrue(failed)
                self.assertEqual(result["error"]["code"], code)
                self.assertNotIn("SECRET", json.dumps(result))

    def test_loop_and_call_budgets_and_duplicate_ids(self) -> None:
        endless = self.client(*(reply(call("reset_view", {}, f"call-{i}"), interaction_id=f"i-{i}") for i in range(4)))
        with self.assertRaises(service.ChatError):
            service.chat("reset", client=endless)
        self.assertEqual(endless.interactions.create.call_count, 4)
        self.assertEqual(endless.interactions.create.call_args.kwargs["generation_config"], {"tool_choice": "none"})
        for response in [reply(*(call("reset_view", {}, str(i)) for i in range(17))),
                         reply(call("reset_view", {}), call("reset_view", {})), reply(call("reset_view", {}, ""))]:
            with self.subTest(response=response), self.assertRaises(service.ChatError):
                service.chat("reset", client=self.client(response))

    def test_missing_final_text_and_bad_result_shape(self) -> None:
        with self.assertRaises(service.ChatError):
            service.chat("Hello", client=self.client(reply()))
        with patch.object(service, "execute_function", return_value={"invalid": float("nan")}):
            result, _ = service.chat("reset", client=self.client(reply(call("reset_view", {})), reply(text="Unable to complete.")))
        self.assertEqual(result["data"][0]["result"]["error"]["code"], "invalid_tool_result")

    def ambiguity(self) -> dict:
        from ai_assistant.data_service import resolve_area
        return resolve_area("Clayton", candidates=[
            {"suburb_id": 1, "suburb_name": "Clayton Central", "short_name": "Central", "sa2_code": "100000001"},
            {"suburb_id": 2, "suburb_name": "Clayton South", "short_name": "South", "sa2_code": "100000002"},
        ])

    def test_ambiguity_reaches_gemini_and_blocks_guessed_tools(self) -> None:
        ambiguity = self.ambiguity()
        client = self.client(
            reply(call("get_area_scores", {"area": "Clayton", "year": 2042}, "data"),
                  call("select_area", {"area": "Clayton South"}, "guess")),
            reply(call("get_area_scores", {"area": "Clayton South", "year": 2042}, "guess-again")),
        )
        with patch.object(service, "execute_function", return_value=ambiguity) as execute:
            result, state = service.chat("What do Clayton's factor positions in 2042 tell us?", client=client)
            execute.assert_called_once_with("get_area_scores", {"area": "Clayton", "year": 2042})
        self.assertEqual(result["message"], ambiguity["message"])
        self.assertEqual(result["actions"], [])
        sent = client.interactions.create.call_args.kwargs
        self.assertEqual(sent["generation_config"], {"tool_choice": "none"})
        self.assertFalse(sent["input"][0]["is_error"])
        self.assertEqual(json.loads(sent["input"][0]["result"][0]["text"])["matches"], ambiguity["matches"])
        self.assertEqual(state["area_clarification"], ambiguity)

    def test_clarification_requires_selection_and_resumes_with_code(self) -> None:
        state = {"area_clarification": self.ambiguity(), "previous_interaction_id": "clarify"}
        client = Mock()
        result, unchanged = service.chat("yes", state, client)
        client.interactions.create.assert_not_called()
        self.assertEqual(result["message"], state["area_clarification"]["message"])
        self.assertEqual(unchanged, state)
        for selection in ("Clayton South please", "100000002"):
            client = self.client(reply(call("get_area_scores", {"area": "Clayton", "year": 2042})), reply(text="Returned positions."))
            with patch.object(service, "execute_function", return_value={"sa2_code": "100000002", "year": 2042}) as execute:
                result, updated = service.chat(selection, state, client)
                execute.assert_called_once_with("get_area_scores", {"area": "100000002", "year": 2042})
            self.assertNotIn("area_clarification", updated)
            self.assertIn("area_clarification", state)
            self.assertEqual(client.interactions.create.call_args_list[0].kwargs["previous_interaction_id"], "clarify")

    def test_area_not_found_is_a_conversation_result(self) -> None:
        from ai_assistant.data_service import AreaResolutionError, resolve_area
        missing = resolve_area("Atlantis", candidates=[])
        with patch.object(service, "execute_function", side_effect=AreaResolutionError(missing)):
            result, failed = service.tool_result("get_area_scores", {"area": "Atlantis", "year": 2042})
        self.assertFalse(failed)
        self.assertEqual(result["status"], "not_found")
        client = self.client(reply(call("get_area_scores", {"area": "Atlantis", "year": 2042})), reply(text="Invented answer"))
        with patch.object(service, "execute_function", return_value=missing):
            result, state = service.chat("Atlantis?", client=client)
        self.assertEqual(result["message"], missing["message"])
        self.assertNotIn("area_clarification", state)


@override_settings(ROOT_URLCONF=__name__, SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies")
class ChatHTTPTests(SimpleTestCase):
    def setUp(self) -> None:
        cache.clear()
        self.client = Client()
        self.enterContext(patch("ai_assistant.functions.validate_supported_year"))

    def post(self, payload, path="/api/ai/chat/"):
        return self.client.post(path, data=json.dumps(payload), content_type="application/json")

    def test_request_and_response_contract(self) -> None:
        upstream = Mock()
        upstream.interactions.create.return_value = reply(text="Hello")
        with patch.object(service, "get_client", return_value=upstream):
            response = self.post({"message": "Hello"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "Hello", "actions": [], "data": None})
        self.assertIn("sessionid", response.cookies)

    def test_canonical_and_legacy_routes_share_the_same_view(self) -> None:
        with patch.object(views, "chat", return_value=(
            {"message": "ok", "actions": [], "data": None}, {},
        )) as run:
            canonical = self.post({"message": "Hello"}, "/api/v3/ai/chat/")
            legacy = self.post({"message": "Hello"}, "/api/ai/chat/")
        self.assertEqual(canonical.status_code, 200)
        self.assertEqual(legacy.status_code, 200)
        self.assertEqual(run.call_count, 2)

    def test_bad_requests_fail_before_gemini(self) -> None:
        cases = [[], "hello", None, {}, {"message": ""}, {"message": " "}, {"message": None},
                 {"message": 1}, {"message": True}, {"message": "x" * 4001},
                 {"message": "hi", "previous_interaction_id": "someone-else"},
                 {"message": "hi", "ui_state": {"year": True}},
                 {"message": "hi", "ui_state": {"sa2_code": "abcdefghi"}},
                 {"message": "hi", "ui_state": {"previous_recommendations": []}}]
        with patch.object(views, "chat") as run:
            for payload in cases:
                with self.subTest(payload=payload):
                    self.assertEqual(self.post(payload).status_code, 400)
            run.assert_not_called()

    def test_optional_personalised_context_and_canonical_factor_validation(self) -> None:
        accepted = [
            {"message": "What does Top 5 mean?"},
            {"message": "Hello", "context": None},
            {"message": "Explain this", "context": {}},
            {"message": "Explain this", "context": {"year": 2026}},
            {"message": "Explain this", "context": {"year": None}},
            {"message": "Explain this", "context": {"selected_area": None}},
            {"message": "Explain this", "context": {
                "selected_factors": ["housing"],
                "preferences": {"housing": 600},
                "importance": {"housing": 5},
                "results": {"areas": [{"area_name": "Box Hill"}]},
            }},
        ]
        with patch.object(views, "chat", return_value=(
            {"message": "ok", "actions": [], "data": None}, {},
        )) as run:
            for payload in accepted:
                with self.subTest(payload=payload):
                    self.assertEqual(self.post(payload).status_code, 200)
        self.assertEqual(run.call_count, len(accepted))

        invalid_contexts = [
            {"year": True},
            {"selected_area": {}},
            {"selected_area": "Box Hill"},
            {"selected_factors": ["climate"]},
            {"importance": {"schools": 3}},
            {"preferences": {"walkability": "high"}},
            {"results": {"areas": [{
                "area_name": "Box Hill", "factor_matches": {"safety": 80},
            }]}},
        ]
        with patch.object(views, "chat") as run:
            for context in invalid_contexts:
                response = self.post({"message": "Explain this", "context": context})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["error"]["code"], "INVALID_REQUEST")
            run.assert_not_called()

    def test_supplied_results_are_authoritative_and_recommendation_tool_is_not_used(self) -> None:
        context = {
            "year": 2026,
            "selected_area": {"code": "SA2_CODE", "name": "Box Hill"},
            "selected_factors": ["housing", "transport", "green_space"],
            "results": {"areas": [{
                "area_code": "SA2_CODE", "area_name": "Box Hill",
                "liveability_score": 74, "rank": 8, "is_top_5": False,
                "outside_preferred_range": True,
                "factor_matches": {"housing": 42, "transport": 91, "green_space": 78},
                "no_data_factors": ["education"],
            }]},
        }
        upstream = Mock()
        upstream.interactions.create.return_value = reply(
            text="The supplied score is 74; education is unavailable and the area is excluded."
        )
        with patch.object(service, "get_client", return_value=upstream), patch(
            "ai_assistant.functions.recommend_areas"
        ) as recommend, patch("ai_assistant.functions.get_area_scores") as factual:
            response = self.post({
                "message": "Why is Box Hill a good match for me?", "context": context,
            }, "/api/v3/ai/chat/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {"message", "actions", "data"})
        recommend.assert_not_called()
        factual.assert_not_called()
        request = upstream.interactions.create.call_args.kwargs
        self.assertEqual(request["tools"], [])
        supplied = request["input"]
        for fragment in ('"liveability_score":74', '"rank":8',
                         '"outside_preferred_range":true', '"education"'):
            self.assertIn(fragment, supplied)
        instruction = request["system_instruction"]
        self.assertIn("never calculate, regenerate, reorder", instruction)
        self.assertIn("Never describe them as", instruction)
        self.assertIn('"label":"Outside preferred range"', instruction)

    def test_neutral_positions_cannot_overwrite_supplied_score_or_rank(self) -> None:
        upstream = Mock()
        upstream.interactions.create.return_value = reply(text="Supplied score 88, rank 2.")
        context = {"results": {"areas": [{
            "area_name": "Box Hill", "liveability_score": 88, "rank": 2,
            "factor_matches": {"housing": 10},
        }]}}
        with patch.object(service, "get_client", return_value=upstream), patch.object(
            service, "execute_function"
        ) as execute:
            response = self.post({
                "message": "Explain my personalised liveability score and rank",
                "context": context,
            })
        self.assertEqual(response.status_code, 200)
        execute.assert_not_called()
        self.assertIn('"liveability_score":88', upstream.interactions.create.call_args.kwargs["input"])
        self.assertIn('"rank":2', upstream.interactions.create.call_args.kwargs["input"])

    def test_malformed_json_has_safe_envelope(self) -> None:
        response = self.client.post("/api/ai/chat/", data='{"message":', content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"error": {
            "code": "INVALID_REQUEST", "message": "Please provide a valid chat request.",
        }})

    def test_clarification_and_followup_through_real_service_and_session(self) -> None:
        ambiguity = ChatServiceTests().ambiguity()
        upstream = Mock()
        upstream.interactions.create.side_effect = [
            reply(call("get_area_scores", {"area": "Clayton", "year": 2042})),
            reply(text="Please clarify", interaction_id="clarification-1"),
            reply(call("get_area_scores", {"area": "Clayton", "year": 2042})),
            reply(text="These are Clayton Central's returned positions.", interaction_id="answer-2"),
        ]
        evidence = {"area": "Clayton Central", "sa2_code": "100000001", "year": 2042, "overall_score": None}
        with patch.object(service, "get_client", return_value=upstream), patch.object(service, "execute_function", side_effect=[ambiguity, evidence]) as execute:
            first = self.post({"message": "What do Clayton's factor positions in 2042 tell us?"})
            self.assertEqual(first.status_code, 200)
            self.assertEqual(first.json()["message"], ambiguity["message"])
            self.assertEqual(first.json()["actions"], [])
            self.assertIn("sessionid", first.cookies)
            saved = self.client.session[views.SESSION_KEY]
            self.assertEqual(saved["area_clarification"], ambiguity)
            self.assertEqual(saved["previous_interaction_id"], "clarification-1")
            self.assertNotIn("previous_interaction_id", first.content.decode())
            vague = self.post({"message": "yes"})
            self.assertEqual(vague.json()["message"], ambiguity["message"])
            self.assertEqual(upstream.interactions.create.call_count, 2)
            second = self.post({"message": "Clayton Central"})
            self.assertEqual(second.status_code, 200)
            execute.assert_called_with("get_area_scores", {"area": "100000001", "year": 2042})
            self.assertEqual(upstream.interactions.create.call_args_list[2].kwargs["previous_interaction_id"], "clarification-1")
            self.assertEqual(second.json()["data"][0]["result"], evidence)
            self.assertNotIn("area_clarification", self.client.session[views.SESSION_KEY])

    def test_actions_through_http_are_structured_and_allowlisted(self) -> None:
        upstream = Mock()
        upstream.interactions.create.side_effect = [
            reply(call("set_year", {"year": 2042})), reply(text="Requested year 2042."),
        ]
        with patch.object(service, "get_client", return_value=upstream):
            response = self.post({"message": "Set the year to 2042"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["actions"], [
            {"type": "ui_action", "action": "set_year", "parameters": {"year": 2042}}
        ])
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_invalid_service_output_fails_before_session_mutation(self) -> None:
        for result in (
            {"message": "ok", "actions": [], "data": float("nan")},
            {"message": "ok", "actions": [{"action": "javascript"}], "data": None},
            {"actions": [], "data": None},
        ):
            with self.subTest(result=result), patch.object(views, "chat", return_value=(result, {"previous_interaction_id": "bad"})):
                response = self.post({"message": "Hello"})
            self.assertEqual(response.status_code, 500)
            self.assertEqual(response.json()["error"]["code"], "INTERNAL_ERROR")
            self.assertNotIn("sessionid", response.cookies)

    def test_session_save_failure_has_safe_json(self) -> None:
        from django.db import OperationalError
        with patch.object(views, "chat", return_value=({"message": "ok", "actions": [], "data": None}, {"previous_interaction_id": "next"})), patch(
            "django.contrib.sessions.backends.signed_cookies.SessionStore.save", side_effect=OperationalError("SECRET password SQL")
        ):
            response = self.post({"message": "Hello"})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"]["code"], "AI_UNAVAILABLE")
        self.assertNotIn("SECRET", response.content.decode())

    @override_settings(
        MIDDLEWARE=["corsheaders.middleware.CorsMiddleware", "ai_assistant.middleware.ChatSessionMiddleware"],
        CORS_ALLOWED_ORIGINS=["http://localhost:5173"], CORS_ALLOW_CREDENTIALS=True,
    )
    def test_credentialed_cors_for_allowed_origin_and_session_failures(self) -> None:
        from django.db import OperationalError
        payload = json.dumps({"message": "Hello"})
        with patch.object(views, "chat", return_value=({"message": "ok", "actions": [], "data": None}, {"previous_interaction_id": "next"})):
            response = self.client.post("/api/ai/chat/", payload, content_type="application/json", HTTP_ORIGIN="http://localhost:5173")
            self.assertEqual(response["Access-Control-Allow-Origin"], "http://localhost:5173")
            self.assertEqual(response["Access-Control-Allow-Credentials"], "true")
            self.assertIn("sessionid", response.cookies)
            rejected = self.client.post("/api/ai/chat/", payload, content_type="application/json", HTTP_ORIGIN="https://untrusted.invalid")
            self.assertNotIn("Access-Control-Allow-Origin", rejected)
            with patch("django.contrib.sessions.backends.signed_cookies.SessionStore.save", side_effect=OperationalError("SECRET")):
                failed = self.client.post("/api/ai/chat/", payload, content_type="application/json", HTTP_ORIGIN="http://localhost:5173")
            self.assertEqual(failed.status_code, 503)
            self.assertEqual(failed["Access-Control-Allow-Credentials"], "true")

    def test_sessions_followups_and_reset_are_isolated(self) -> None:
        def respond(message, state):
            updated = {**state, "previous_interaction_id": "next"}
            return {"message": "ok", "actions": [], "data": None}, updated
        with patch.object(views, "chat", side_effect=respond) as run:
            self.post({"message": "Hello", "ui_state": {"selected_area": "Clayton", "year": 2042}})
            self.post({"message": "What about 2052?"})
            self.assertEqual(run.call_args.args[1]["ui_state"]["selected_area"], "Clayton")
            self.assertEqual(run.call_args.args[1]["previous_interaction_id"], "next")
            other = Client()
            other.post("/api/ai/chat/", data=json.dumps({"message": "Hello"}), content_type="application/json")
            self.assertEqual(run.call_args.args[1], {})
            self.post({"message": "Start again", "reset_context": True})
            self.assertEqual(run.call_args.args[1], {})

    def test_personalised_context_persists_for_followup_and_reset_clears_it(self) -> None:
        def respond(message, state):
            return {"message": "ok", "actions": [], "data": None}, {
                **state, "previous_interaction_id": "next",
            }

        context = {"results": {"areas": [{
            "area_name": "Box Hill", "liveability_score": 74,
        }]}}
        with patch.object(views, "chat", side_effect=respond) as run:
            self.post({"message": "Explain this", "context": context})
            self.post({"message": "What about its rank?"})
            self.assertEqual(run.call_args.args[1]["frontend_context"], context)
            self.post({"message": "Start over", "reset_context": True})
            self.assertNotIn("frontend_context", run.call_args.args[1])

    def test_frontend_snapshot_supersedes_requested_state(self):
        def respond(message, state):
            updated = {**state, "requested_ui_state": {"year": 2042}, "pending_actions": [{"action": "set_year"}]}
            return {"message": "ok", "actions": [], "data": None}, updated
        with patch.object(views, "chat", side_effect=respond) as run:
            self.post({"message": "Show 2042"})
            self.post({"message": "What is selected?", "ui_state": {"year": 2026}})
        received = run.call_args.args[1]
        self.assertNotIn("requested_ui_state", received)
        self.assertEqual(received["ui_state"], {"year": 2026})
        self.assertEqual(received["pending_actions"], [])

    def test_api_and_unexpected_errors_do_not_expose_secrets(self) -> None:
        from django.db import OperationalError
        cases = [
            (service.ChatError("Unavailable", "gemini_unavailable"), 500, "INTERNAL_ERROR"),
            (service.ChatError("Not configured", "assistant_unavailable", 503), 503, "AI_UNAVAILABLE"),
            (service.ChatError("Unavailable", "gemini_unavailable", 503), 503, "AI_UNAVAILABLE"),
            (service.ChatError("Invalid response", "invalid_model_response"), 500, "INTERNAL_ERROR"),
            (OperationalError("SECRET password SQL"), 503, "AI_UNAVAILABLE"),
            (RuntimeError("SECRET"), 500, "INTERNAL_ERROR"),
        ]
        for error, status, code in cases:
            with self.subTest(error=type(error).__name__, status=status), patch.object(
                views, "chat", side_effect=error,
            ):
                response = self.post({"message": "Hello"})
            self.assertEqual(response.status_code, status)
            self.assertNotIn("SECRET", response.content.decode())
            self.assertEqual(response.json()["error"]["code"], code)

    def test_provider_rate_limit_has_safe_public_contract(self) -> None:
        upstream = Mock()
        error = RuntimeError("SECRET provider quota details")
        error.status_code = 429
        upstream.interactions.create.side_effect = error
        with patch.object(service, "get_client", return_value=upstream), patch.object(
            service.time, "sleep",
        ):
            response = self.post({"message": "Hello"})
        self.assertEqual(upstream.interactions.create.call_count, 3)
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json()["error"]["code"], "RATE_LIMITED")
        self.assertNotIn("SECRET", response.content.decode())

    def test_exhausted_provider_unavailability_has_safe_public_contract(self) -> None:
        upstream = Mock()
        error = RuntimeError("SECRET provider outage details")
        error.status_code = 503
        upstream.interactions.create.side_effect = error
        with patch.object(service, "get_client", return_value=upstream), patch.object(
            service.time, "sleep",
        ), patch.dict(service.os.environ, {"GEMINI_FALLBACK_MODEL": ""}):
            response = self.post({"message": "Hello"})
        self.assertEqual(upstream.interactions.create.call_count, 3)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"]["code"], "AI_UNAVAILABLE")
        self.assertNotIn("SECRET", response.content.decode())

    def test_method_media_type_and_throttle(self) -> None:
        self.assertEqual(self.client.get("/api/ai/chat/").status_code, 405)
        unsupported = self.client.post("/api/ai/chat/", data={"message": "hi"})
        self.assertEqual(unsupported.status_code, 400)
        self.assertEqual(unsupported.json()["error"]["code"], "INVALID_REQUEST")
        with patch.object(views, "chat", return_value=({"message": "ok", "actions": [], "data": None}, {})):
            responses = [self.post({"message": "hi"}) for _ in range(21)]
        self.assertEqual(responses[-1].status_code, 429)
        self.assertEqual(responses[-1].json()["error"]["code"], "RATE_LIMITED")


class FakeAPITimeoutError(RuntimeError):
    """Stand-in for SDK-independent retry tests; the real type is tested separately."""


class GeminiRetryTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(service, "GEMINI_TIMEOUT_ERRORS", (FakeAPITimeoutError,)))

    def failure(self, status):
        error = RuntimeError("SECRET upstream response")
        error.status_code = status
        return error

    def test_only_transient_statuses_retry_then_succeed(self) -> None:
        for status in (429, 500, 502, 503, 504):
            client = Mock()
            response = reply(text="ok")
            client.interactions.create.side_effect = [self.failure(status), response]
            with self.subTest(status=status), patch.object(service.time, "sleep") as sleep:
                self.assertIs(service.create_interaction(client, input="hello"), response)
            self.assertEqual(client.interactions.create.call_count, 2)
            sleep.assert_called_once_with(0.5)
            self.assertEqual(client.interactions.create.call_args_list[0], client.interactions.create.call_args_list[1])

    def test_exhaustion_stops_after_three_total_attempts(self) -> None:
        cases = [
            (self.failure(429), 429, "RATE_LIMITED"),
            (self.failure(503), 503, "gemini_unavailable"),
            (FakeAPITimeoutError("SECRET timeout"), 503, "gemini_unavailable"),
        ]
        for error, expected_status, expected_code in cases:
            client = Mock()
            client.interactions.create.side_effect = error
            with self.subTest(error=type(error).__name__, status=getattr(error, "status_code", None)), patch.object(
                service.time, "sleep"
            ) as sleep, self.assertRaises(service.ChatError) as caught:
                service.create_interaction(client, input="hello")
            self.assertEqual(client.interactions.create.call_count, 3)
            self.assertEqual([item.args[0] for item in sleep.call_args_list], [0.5, 1.0])
            self.assertEqual(caught.exception.status, expected_status)
            self.assertEqual(caught.exception.code, expected_code)
            self.assertNotIn("SECRET", str(caught.exception))
            self.assertTrue(caught.exception.__suppress_context__)

    def test_api_timeout_retries_with_or_without_preceding_429(self) -> None:
        for preceding in ([], [self.failure(429)]):
            client = Mock()
            response = reply(text="ok")
            client.interactions.create.side_effect = preceding + [FakeAPITimeoutError("SECRET timeout"), response]
            with self.subTest(preceding_429=bool(preceding)), patch.object(service.time, "sleep") as sleep:
                self.assertIs(service.create_interaction(client, input="hello", timeout=90), response)
            self.assertEqual(client.interactions.create.call_count, len(preceding) + 2)
            self.assertEqual([item.args[0] for item in sleep.call_args_list], [0.5, 1.0] if preceding else [0.5])
            for call_args in client.interactions.create.call_args_list:
                self.assertEqual(call_args.kwargs, {"input": "hello", "timeout": 90})

    def test_permanent_and_statusless_failures_are_not_retried(self) -> None:
        for status in (400, 401, 403, 404, 408, 409, 501, None):
            client = Mock()
            client.interactions.create.side_effect = self.failure(status)
            with self.subTest(status=status), patch.object(service.time, "sleep") as sleep, self.assertRaises(service.ChatError) as caught:
                service.create_interaction(client, input="hello")
            client.interactions.create.assert_called_once()
            sleep.assert_not_called()
            self.assertEqual(caught.exception.status, 503)
            self.assertNotIn("SECRET", str(caught.exception))

    def test_retry_after_tool_execution_does_not_repeat_action(self) -> None:
        client = Mock()
        client.interactions.create.side_effect = [reply(call("reset_view", {})), self.failure(429),
                                                   FakeAPITimeoutError("SECRET timeout"), reply(text="Reset requested.")]
        with patch.object(service.time, "sleep"), patch.object(service, "execute_function", wraps=service.execute_function) as execute:
            result, state = service.chat("Reset the view", client=client)
        execute.assert_called_once_with("reset_view", {})
        self.assertEqual(len(result["actions"]), 1)
        self.assertEqual(len(state["pending_actions"]), 1)
        self.assertEqual(client.interactions.create.call_count, 4)
        self.assertTrue(all(item.kwargs["timeout"] == 90 for item in client.interactions.create.call_args_list))


class GeminiFallbackTests(unittest.TestCase):
    def setUp(self):
        self.primary = "gemini-3.5-flash-lite"
        self.fallback = "gemma-4-31b-it"
        self.enterContext(patch.dict(service.os.environ, {
            "GEMINI_MODEL": self.primary, "GEMINI_FALLBACK_MODEL": self.fallback,
        }))
        self.enterContext(patch.object(service, "GEMINI_TIMEOUT_ERRORS", (FakeAPITimeoutError,)))
        self.sleep = self.enterContext(patch.object(service.time, "sleep"))
        self.client = Mock()

    @staticmethod
    def failure(status):
        error = RuntimeError("SECRET upstream response")
        error.status_code = status
        return error

    def models(self):
        return [request.kwargs["model"] for request in self.client.interactions.create.call_args_list]

    def test_primary_success_does_not_invoke_fallback(self):
        response = reply(text="ok")
        self.client.interactions.create.return_value = response
        self.assertIs(service.create_interaction(self.client, model=self.primary, input="hello"), response)
        self.assertEqual(self.models(), [self.primary])
        self.sleep.assert_not_called()

    def test_primary_recovers_before_exhaustion_without_fallback(self):
        response = reply(text="ok")
        self.client.interactions.create.side_effect = [self.failure(503), self.failure(503), response]
        self.assertIs(service.create_interaction(self.client, model=self.primary, input="hello"), response)
        self.assertEqual(self.models(), [self.primary] * 3)

    def test_three_primary_503s_fall_back_once_with_same_interaction(self):
        response = reply(text="ok")
        self.client.interactions.create.side_effect = [self.failure(503)] * 3 + [response]
        arguments = {"model": self.primary, "input": [{"type": "function_result", "call_id": "completed-tool"}],
                     "tools": service.TOOLS, "system_instruction": service.SYSTEM_PROMPT,
                     "previous_interaction_id": "prior-interaction", "store": True, "timeout": 90,
                     "generation_config": {"tool_choice": "none"}}
        # An unset override uses the documented secondary model default.
        service.os.environ.pop("GEMINI_FALLBACK_MODEL")
        self.assertIs(service.create_interaction(self.client, **arguments), response)
        self.assertEqual(self.models(), [self.primary] * 3 + [self.fallback])
        self.assertEqual(self.client.interactions.create.call_args.kwargs, {**arguments, "model": self.fallback})
        self.assertIs(self.client.interactions.create.call_args.kwargs["input"], arguments["input"])
        self.assertEqual([item.args[0] for item in self.sleep.call_args_list], [0.5, 1.0])

    def test_fallback_failure_stops_after_four_calls_with_safe_error(self):
        for status in (503, 400):
            self.client.reset_mock()
            self.client.interactions.create.side_effect = [self.failure(503)] * 3 + [self.failure(status)]
            with self.subTest(status=status), self.assertRaises(service.ChatError) as caught:
                service.create_interaction(self.client, model=self.primary, input="hello")
            self.assertEqual(self.models(), [self.primary] * 3 + [self.fallback])
            self.assertEqual(caught.exception.status, 503)
            self.assertNotIn("SECRET", str(caught.exception))
            self.assertTrue(caught.exception.__suppress_context__)

    def test_permanent_or_backend_errors_never_invoke_fallback(self):
        for error in [*(self.failure(status) for status in (400, 401, 403, 404, 422, None)),
                      repository.DataAccessError("Test-only backend failure")]:
            self.client.reset_mock()
            self.client.interactions.create.side_effect = error
            with self.subTest(error=type(error).__name__, status=getattr(error, "status_code", None)), self.assertRaises(service.ChatError):
                service.create_interaction(self.client, model=self.primary, input="hello")
            self.assertEqual(self.models(), [self.primary])
        self.sleep.assert_not_called()

    def test_other_transient_errors_keep_retries_without_model_switch(self):
        for error in [*(self.failure(status) for status in (429, 500, 502, 504)), FakeAPITimeoutError("test timeout")]:
            self.client.reset_mock()
            self.sleep.reset_mock()
            self.client.interactions.create.side_effect = error
            with self.subTest(error=type(error).__name__), self.assertRaises(service.ChatError) as caught:
                service.create_interaction(self.client, model=self.primary, input="hello")
            self.assertEqual(self.models(), [self.primary] * 3)
            self.assertEqual(caught.exception.status, 429 if getattr(error, "status_code", None) == 429 else 503)
            self.assertEqual([item.args[0] for item in self.sleep.call_args_list], [0.5, 1.0])

    def test_disabled_or_identical_fallback_does_not_repeat_primary(self):
        for fallback in ("", self.primary):
            self.client.reset_mock()
            self.client.interactions.create.side_effect = self.failure(503)
            with self.subTest(fallback=fallback), patch.dict(service.os.environ, {"GEMINI_FALLBACK_MODEL": fallback}), self.assertRaises(service.ChatError):
                service.create_interaction(self.client, model=self.primary, input="hello")
            self.assertEqual(self.models(), [self.primary] * 3)

    def test_configured_models_and_fallback_do_not_replay_completed_tools(self):
        self.client.interactions.create.side_effect = [reply(call("reset_view", {})),
                                                       *([self.failure(503)] * 3), reply(text="Reset requested.")]
        with patch.dict(service.os.environ, {"GEMINI_MODEL": "configured-primary", "GEMINI_FALLBACK_MODEL": "configured-secondary"}), patch.object(
            service, "execute_function", wraps=service.execute_function
        ) as execute:
            result, state = service.chat("Reset the view", client=self.client)
        execute.assert_called_once_with("reset_view", {})
        self.assertEqual(self.models(), ["configured-primary"] * 4 + ["configured-secondary"])
        self.assertEqual(set(result), {"message", "actions", "data"})
        self.assertEqual(len(result["actions"]), 1)
        self.assertEqual(len(state["pending_actions"]), 1)
        submitted = [request.kwargs for request in self.client.interactions.create.call_args_list[1:]]
        for request in submitted:
            self.assertEqual(request["input"], submitted[0]["input"])
            self.assertEqual(request["previous_interaction_id"], submitted[0]["previous_interaction_id"])


class DjangoExecutorTests(unittest.TestCase):
    @override_settings(AI_ASSISTANT_DB_ENABLED=False)
    def test_existing_django_connection_and_bound_parameters(self) -> None:
        cursor = Mock()
        cursor.description = [("value",)]
        cursor.fetchall.return_value = [(1,)]
        with patch("django.db.connection.cursor") as factory:
            factory.return_value.__enter__.return_value = cursor
            self.assertEqual(repository.execute_read("SELECT %s AS value", (1,)), [{"value": 1}])
            cursor.execute.assert_called_once_with("SELECT %s AS value", (1,))

    def test_expected_read_statements_and_empty_results(self) -> None:
        for sql in (" select\n1", "SHOW TABLES", "DESCRIBE suburb", "DESC suburb"):
            with self.subTest(sql=sql), patch("django.db.connection.cursor") as factory:
                cursor = factory.return_value.__enter__.return_value
                cursor.description = [("value",)]
                cursor.fetchall.return_value = []
                self.assertEqual(repository.execute_read(sql, ()), [])
                cursor.execute.assert_called_once_with(sql, ())

    def test_duplicate_column_names_are_rejected(self) -> None:
        with patch("django.db.connection.cursor") as factory:
            cursor = factory.return_value.__enter__.return_value
            cursor.description = [("value",), ("value",)]
            with self.assertRaises(repository.DataIntegrityError):
                repository.execute_read("SELECT 1 AS value, 2 AS value", ())

    def test_parameter_values_are_not_checked_as_sql(self) -> None:
        payload = "Clayton'; DROP TABLE suburb; --"
        with patch("django.db.connection.cursor") as factory:
            cursor = factory.return_value.__enter__.return_value
            cursor.description = [("suburb_name",)]
            cursor.fetchall.return_value = []
            repository.execute_read("SELECT suburb_name FROM v_suburb_positions WHERE suburb_name = %s", (payload,))
            self.assertEqual(cursor.execute.call_args.args[1], (payload,))

    @override_settings(AI_ASSISTANT_DB_ENABLED=True)
    def test_writes_and_database_errors_are_rejected(self) -> None:
        from django.db import OperationalError
        with patch("django.db.connection.cursor", side_effect=OperationalError("SECRET")):
            with self.assertRaises(repository.DataAccessError) as caught:
                repository.execute_read("SELECT 1", ())
            self.assertNotIn("SECRET", str(caught.exception))
        for sql in (
            "INSERT INTO suburb VALUES (1)", "UPDATE suburb SET name = 'x'",
            "DELETE FROM suburb", "DROP TABLE suburb", "ALTER TABLE suburb ADD x INT",
            "CREATE TABLE x (id INT)", "TRUNCATE TABLE suburb", "SELECT 1; DROP TABLE suburb",
            "SELECT 1 INTO OUTFILE '/tmp/test'", "SELECT * FROM suburb FOR UPDATE",
            "SELECT 1 /*! INTO OUTFILE '/tmp/test' */", "SELECT 1 -- comment",
            "SELECT 1 # comment", "", None, "SELECTED value", "CALL write_data()",
        ):
            with self.subTest(sql=sql), patch("django.db.connection.cursor") as factory, self.assertRaises(ValueError):
                repository.execute_read(sql, ())
            factory.assert_not_called()


if __name__ == "__main__":
    unittest.main()
