"""Local contract tests: no Gemini, environment credentials, Django or database."""

import inspect
import json
import unittest
from unittest.mock import patch

if __package__:
    from . import functions as f
    from .constants import SUPPORTED_FACTORS
    from .dispatcher import FUNCTION_HANDLERS, execute_function
    from .tools import TOOLS
    from .validators import validate_weights
else:
    import functions as f
    from constants import SUPPORTED_FACTORS
    from dispatcher import FUNCTION_HANDLERS, execute_function
    from tools import TOOLS
    from validators import validate_weights


class FrameworkTests(unittest.TestCase):
    def test_data_interfaces_are_explicitly_unimplemented(self) -> None:
        calls = {
            "get_area_scores": {"area": "Clayton", "year": 2042},
            "compare_areas": {"areas": ["Clayton", "Box Hill"], "year": 2042},
            "get_area_timeseries": {"area": "Clayton"},
            "search_areas": {"year": 2042, "constraints": {"housing": {"min": 60}}},
            "get_top_areas": {"year": 2042},
            "get_change_rankings": {"start_year": 2032, "end_year": 2042},
            "recommend_areas": {"year": 2042, "weights": {"housing": 2.5}},
            "find_similar_areas": {"area": "Clayton", "year": 2042},
            "get_data_metadata": {},
            "get_ui_state": {},
        }
        for name, arguments in calls.items():
            with self.subTest(name=name), self.assertRaisesRegex(NotImplementedError, name):
                execute_function(name, arguments)

    def test_invalid_inputs_fail_before_integration(self) -> None:
        cases = [
            ("get_area_scores", {"area": "  ", "year": 2042}),
            ("get_area_scores", {"area": 123, "year": 2042}),
            ("get_area_scores", {"area": "Clayton", "year": True}),
            ("compare_areas", {"areas": ["Clayton"], "year": 2042}),
            ("compare_areas", {"areas": ["Clayton", " clayton "], "year": 2042}),
            ("compare_areas", {"areas": ["Clayton", None], "year": 2042}),
            ("get_area_timeseries", {"area": "Clayton", "factor": "unknown"}),
            ("get_area_timeseries", {"area": "Clayton", "factor": []}),
            ("search_areas", {"year": 2042, "constraints": []}),
            ("search_areas", {"year": 2042, "constraints": {"unknown": {"min": 2}}}),
            ("search_areas", {"year": 2042, "constraints": {"housing": {"min": "60"}}}),
            ("search_areas", {"year": 2042, "constraints": {"housing": {"min": 70, "max": 60}}}),
            ("search_areas", {"year": 2042, "constraints": {"housing": {"gt": 60}}}),
            ("get_top_areas", {"year": 2042, "limit": -1}),
            ("get_change_rankings", {"start_year": 2032, "end_year": 2042, "direction": "up"}),
            ("get_change_rankings", {"start_year": "2032", "end_year": 2042}),
            ("recommend_areas", {"year": 2042, "weights": {"housing": -1}}),
            ("recommend_areas", {"year": 2042, "weights": {"housing": 1}, "excluded_factors": [None]}),
            ("find_similar_areas", {"area": "Clayton", "year": 2042, "factors": "housing"}),
            ("get_data_metadata", {"query_type": ""}),
            ("select_area", {}),
            ("select_area", {"sa2_code": 123}),
            ("select_area", {"area": "", "sa2_code": "test-code"}),
            ("set_active_factors", {"factors": None}),
            ("set_active_factors", {"factors": ["unknown"]}),
            ("show_top_areas", {"year": 2042, "factor": "unknown"}),
        ]
        for name, arguments in cases:
            with self.subTest(name=name, arguments=arguments), self.assertRaises(ValueError):
                execute_function(name, arguments)

    def test_years_require_integers_without_inventing_coverage(self) -> None:
        for value in (True, False, 2042.0, "2042", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                f.set_year(value)
        self.assertEqual(f.set_year(2042)["parameters"], {"year": 2042})

    def test_positive_limits_on_all_applicable_functions(self) -> None:
        calls = [
            ("get_top_areas", {"year": 2042}),
            ("get_change_rankings", {"start_year": 2032, "end_year": 2042}),
            ("recommend_areas", {"year": 2042, "weights": {"housing": 1}}),
            ("find_similar_areas", {"area": "Clayton", "year": 2042}),
            ("show_top_areas", {"year": 2042}),
        ]
        for name, arguments in calls:
            for limit in (0, -1, True, 1.5, "5"):
                with self.subTest(name=name, limit=limit), self.assertRaises(ValueError):
                    execute_function(name, {**arguments, "limit": limit})

    def test_weights_are_finite_non_negative_and_not_normalised(self) -> None:
        for weights in ([], {"unknown": 1}, {None: 1}, {"housing": -1},
                        {"housing": True}, {"housing": "2"},
                        {"housing": float("nan")}, {"housing": float("inf")}):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                validate_weights(weights)
        weights = {"housing": 10.5, "climate": 0}
        validate_weights(weights)
        self.assertEqual(weights, {"housing": 10.5, "climate": 0})

    def test_ui_action_contracts(self) -> None:
        cases = [
            ("select_area", {"area": "Clayton"}, {"area": "Clayton", "sa2_code": None}),
            ("select_area", {"sa2_code": "test-code"}, {"area": None, "sa2_code": "test-code"}),
            ("set_year", {"year": 2042}, {"year": 2042}),
            ("set_active_factors", {"factors": ["housing", "climate"]}, {"factors": ["housing", "climate"]}),
            ("set_active_factors", {"factors": []}, {"factors": []}),
            ("show_top_areas", {"year": 2042}, {"year": 2042, "factor": None, "limit": 5}),
            ("reset_view", {}, {}),
        ]
        for name, arguments, parameters in cases:
            with self.subTest(name=name, arguments=arguments):
                action = execute_function(name, arguments)
                self.assertEqual(action, {"type": "ui_action", "action": name, "parameters": parameters})
                json.dumps(action, allow_nan=False)

    def test_action_does_not_retain_mutable_input(self) -> None:
        factors = ["housing"]
        action = f.set_active_factors(factors)
        factors.clear()
        self.assertEqual(action["parameters"]["factors"], ["housing"])

    def test_dispatcher_rejects_unknown_and_malformed_calls(self) -> None:
        for name, arguments in [("unknown", {}), ([], {}), ("reset_view", []),
                                ("reset_view", {1: 2}), ("set_year", {}),
                                ("set_year", {"year": 2042, "unexpected": 1})]:
            with self.subTest(name=name, arguments=arguments), self.assertRaises(ValueError):
                execute_function(name, arguments)

    def test_dispatcher_preserves_handler_errors(self) -> None:
        for error in (ValueError("invalid"), NotImplementedError("pending")):
            def handler() -> dict:
                raise error

            with patch.dict(FUNCTION_HANDLERS, {"reset_view": handler}):
                with self.assertRaises(type(error)) as caught:
                    execute_function("reset_view", {})
                self.assertIs(caught.exception, error)

    def test_tool_contracts_match_all_fifteen_handlers(self) -> None:
        self.assertEqual(len(TOOLS), 15)
        self.assertEqual({tool["name"] for tool in TOOLS}, set(FUNCTION_HANDLERS))
        for tool in TOOLS:
            with self.subTest(name=tool["name"]):
                self.assertEqual(tool["type"], "function")
                parameters = inspect.signature(FUNCTION_HANDLERS[tool["name"]]).parameters
                schema = tool["parameters"]
                self.assertEqual(set(schema["properties"]), set(parameters))
                required = {name for name, p in parameters.items() if p.default is inspect.Parameter.empty}
                self.assertEqual(set(schema["required"]), required)
                self.assertTrue(tool["description"])
        json.dumps(TOOLS, allow_nan=False)

    def test_all_canonical_factors_are_accepted(self) -> None:
        self.assertEqual(len(SUPPORTED_FACTORS), 6)
        for factor in SUPPORTED_FACTORS:
            with self.subTest(factor=factor):
                self.assertEqual(f.show_top_areas(2042, factor)["parameters"]["factor"], factor)
                with self.assertRaises(NotImplementedError):
                    f.get_area_timeseries("Clayton", factor)


if __name__ == "__main__":
    unittest.main()
