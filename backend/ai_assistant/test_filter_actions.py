"""Offline native tool/HTTP contracts. No Gemini, credentials or RDS access."""

from copy import deepcopy
import json
import unittest
from unittest.mock import Mock, patch

from .test_chat import call, reply  # Configure the existing dummy Django test setup.
from django.core.cache import cache
from django.test import Client, SimpleTestCase, override_settings
from django.urls import include, path

from core.liveability_v3_content import get_liveability_v3_config
from . import service
from .context import use_context, get_ui_state
from .dispatcher import execute_function
from .model_context import compact_result, select_tools
from .serializers import ChatRequestSerializer
from .tools import TOOLS
from .validators import validate_ui_action

urlpatterns = [path("api/ai/", include("ai_assistant.urls"))]


def snapshot():
    return {
        "preferences": {"housing": {"match_type": "at_most", "option_key": None,
                                     "target_position": None, "user_value": 400},
                        "transport": {"match_type": "closest", "option_key": None,
                                       "target_position": 50, "user_value": None}},
        "importance": {"housing": 3, "transport": 2},
        "selected_factors": ["housing", "healthcare", "transport"],
        "hard_limits": {"max_cbd_distance": 20}, "year": 2042,
    }


class FilterActionTests(unittest.TestCase):
    def setUp(self):
        self.state = {"frontend_context": snapshot()}
        self.enterContext(use_context(self.state))

    def test_rent_patch_preserves_every_other_preference_and_limit(self):
        before = deepcopy(self.state)
        result = execute_function("update_preference", {"factor": "housing", "updates": {"user_value": 700}})
        self.assertEqual(result, {"type": "ui_action", "action": "update_preference",
                                 "parameters": {"factor": "housing", "updates": {"user_value": 700}}})
        validate_ui_action(result, "update_preference")
        self.assertEqual(self.state, before)  # Request only, not a frontend acknowledgement.

    def test_importance_levels_aliases_and_removing_factors(self):
        for value in range(1, 6):
            action = execute_function("set_factor_importance", {"factor": "schools", "importance": value})
            self.assertEqual(action["parameters"], {"factor": "education", "importance": value})
            validate_ui_action(action)
        with patch("ai_assistant.functions.active_position_factors", return_value=["housing", "healthcare", "transport"]):
            current = get_ui_state()["active_factors"]
            action = execute_function("set_active_factors", {"factors": [key for key in current if key != "healthcare"]})
        self.assertEqual(action["parameters"]["factors"], ["housing", "transport"])

    def test_supported_limits_do_not_change_soft_preferences(self):
        before = deepcopy(self.state)
        for entry in get_liveability_v3_config()["filters"]:
            for value in (500, None):
                action = execute_function("set_hard_limit", {"key": entry["key"], "value": value})
                validate_ui_action(action)
        self.assertEqual(self.state, before)

    def test_invalid_values_options_and_operations_are_rejected(self):
        cases = [
            ("update_preference", {"factor": "housing", "updates": {"user_value": value}})
            for value in (True, "700", -1, 499, 701, 2001, float("nan"), None)
        ] + [
            ("set_factor_importance", {"factor": "transport", "importance": value})
            for value in (0, 6, True, "high", 2.5)
        ] + [
            ("update_preference", {"factor": "housing", "updates": {"match_type": "execute_js"}}),
            ("update_preference", {"factor": "housing", "updates": {"__proto__": {}}}),
            ("update_preference", {"factor": "unknown", "updates": {"user_value": 700}}),
            ("update_preference", {"factor": "housing", "updates": {}}),
            ("set_hard_limit", {"key": "rent", "value": 500}),
            ("set_hard_limit", {"key": "max_weekly_rent", "value": -1}),
            ("set_hard_limit", {"key": "max_weekly_rent", "value": 500, "operator": "lt"}),
        ]
        before = deepcopy(self.state)
        for name, args in cases:
            with self.subTest(name=name, args=args), self.assertRaises(ValueError):
                execute_function(name, args)
        self.assertEqual(self.state, before)

    def test_configured_option_and_numeric_target_updates(self):
        config = get_liveability_v3_config({"transport": [
            {"key": "fixture_high", "target_position": 80, "user_value": None, "label": "High"},
        ]})
        with patch("core.liveability_v3_service.get_liveability_v3_config", return_value=config):
            action = execute_function("update_preference", {"factor": "transport", "updates": {"option_key": "fixture_high"}})
            self.assertEqual(action["parameters"]["updates"]["target_position"], 80)
            with self.assertRaises(ValueError):
                execute_function("update_preference", {"factor": "transport", "updates": {"option_key": "invented"}})
        action = execute_function("update_preference", {"factor": "transport", "updates": {"target_position": 75}})
        self.assertEqual(action["parameters"]["updates"], {"target_position": 75, "option_key": None})

    def test_filter_intents_have_small_tool_sets_without_data_search(self):
        cases = [
            ("Change rent to 700", "update_preference"),
            ("Set my maximum weekly rent to $600", "update_preference"),
            ("I prefer more green space", "update_preference"),
            ("Schools are not important anymore", "set_factor_importance"),
            ("Set transport importance to high", "set_factor_importance"),
            ("Remove healthcare from my selected factors", "set_active_factors"),
            ("Only consider areas with rent below $500", "set_hard_limit"),
        ]
        for message, name in cases:
            with self.subTest(message=message):
                names = {tool["name"] for tool in select_tools(message, {})}
                self.assertIn(name, names)
                self.assertLessEqual(len(names), 4)
                self.assertNotIn("search_areas", names)
                self.assertNotIn("recommend_areas", names)

    def test_preference_tool_enums_match_supported_explorer_factors(self):
        expected = {entry["key"] for entry in get_liveability_v3_config()["factors"]} | {"schools"}
        for tool in TOOLS:
            if tool["name"] in {"update_preference", "set_factor_importance"}:
                self.assertEqual(set(tool["parameters"]["properties"]["factor"]["enum"]), expected)

    def test_model_compaction_preserves_preference_ranges_and_allowed_options(self):
        result = execute_function("get_filter_options", {"factor": "housing"})
        projected = compact_result("get_filter_options", result)
        self.assertEqual(projected["controls"]["housing"], {"min": 500, "max": 2000, "step": 50})
        self.assertEqual(projected["importance_labels"]["4"], "High")
        self.assertEqual(projected["hard_limits"], result["hard_limits"])
        self.assertIsNot(projected, result)

    def test_native_tool_flow_returns_pending_action_and_confirmed_context_stays_unchanged(self):
        client = Mock()
        client.interactions.create.side_effect = [reply(call("get_ui_state", {})),
            reply(call("update_preference", {"factor": "housing", "updates": {"user_value": 700}}, "edit")),
            reply(text="Your maximum rent is now $700.")]
        result, state = service.chat("Change rent to 700", self.state, client)
        self.assertEqual(set(result), {"message", "actions", "data"})
        self.assertEqual(result["actions"][0]["parameters"]["updates"], {"user_value": 700})
        self.assertIn("once they are applied", result["message"])
        self.assertEqual(state["frontend_context"]["preferences"]["housing"]["user_value"], 400)
        self.assertEqual(client.interactions.create.call_count, 3)
        self.assertTrue(all("error" not in item["result"] for item in result["data"]))

    def test_ambiguous_command_can_clarify_without_mutation(self):
        client = Mock()
        client.interactions.create.return_value = reply(text="Would you like to remove Education or lower its importance?")
        result, state = service.chat("Schools are not important anymore", self.state, client)
        self.assertEqual(result["actions"], [])
        self.assertEqual(state["frontend_context"], self.state["frontend_context"])
        self.assertIn("clarification", service.SYSTEM_PROMPT)

    def test_soft_preference_cannot_silently_emit_a_hard_limit(self):
        client = Mock()
        client.interactions.create.side_effect = [reply(call("set_hard_limit", {"key": "max_weekly_rent", "value": 700})), reply(text="Done.")]
        result, _ = service.chat("Change rent to 700", self.state, client)
        self.assertEqual(result["actions"], [])
        self.assertEqual(result["data"][0]["result"]["error"]["code"], "tool_not_available")
        self.assertNotEqual(result["message"], "Done.")

    def test_raw_schema_text_is_not_a_conversation_message(self):
        for text in ('{"match_type": "at_most"}', "```json\n{}\n```", "target_position = 70", "get_area_scores(...) returned data."):
            client = Mock()
            client.interactions.create.return_value = reply(text=text)
            result, _ = service.chat("Hello", client=client)
            self.assertNotIn(text, result["message"])
            self.assertIsNone(result["data"])
        text = service.conversational_message(
            "No areas match {'housing': {'max': 20}}. Missing data was excluded.", [], [])
        self.assertIn("No areas match", text)
        self.assertIn("Missing data was excluded", text)
        self.assertNotIn("{", text)


@override_settings(ROOT_URLCONF=__name__, SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies")
class FilterHTTPTests(SimpleTestCase):
    def test_existing_endpoint_accepts_context_and_preserves_response_contract(self):
        for url in ("/api/ai/chat/",):
            cache.clear()
            client = Client()
            model = Mock()
            model.interactions.create.side_effect = [
                reply(call("update_preference", {"factor": "housing", "updates": {"user_value": 700}})),
                reply(text="I've requested that preference."),
            ]
            with patch.object(service, "get_client", return_value=model):
                response = client.post(url, data=json.dumps({"message": "Change rent to 700", "context": snapshot()}), content_type="application/json")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(set(response.json()), {"message", "actions", "data"})
            self.assertEqual(len(response.json()["actions"]), 1)
            confirmed = snapshot()
            confirmed["preferences"]["housing"]["user_value"] = 700
            model.interactions.create.side_effect = [reply(call("get_ui_state", {})), reply(text="Your reported budget is $700.")]
            with patch.object(service, "get_client", return_value=model):
                response = client.post(url, data=json.dumps({"message": "What is my current setting?", "context": confirmed, "ui_state": {"year": 2042}}), content_type="application/json")
            state = response.json()["data"][0]["result"]
            self.assertEqual(state["preferences"]["housing"]["user_value"], 700)
            self.assertEqual(state["pending_actions"], [])

    def test_context_rejects_unknown_keys_and_nonfinite_values(self):
        for context in ({"preferences": {"execute": "code"}}, {"importance": {"housing": float("nan")}}, {"unknown": True}):
            serializer = ChatRequestSerializer(data={"message": "Hello", "context": context})
            self.assertFalse(serializer.is_valid())


if __name__ == "__main__":
    unittest.main()
