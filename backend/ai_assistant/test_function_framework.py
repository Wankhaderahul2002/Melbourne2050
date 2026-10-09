"""Local contract tests: no Gemini, environment credentials, Django or database."""

import inspect
import json
import sqlite3
import unittest
from decimal import Decimal
from unittest.mock import patch

if __package__:
    from . import functions as f
    from .constants import SUPPORTED_FACTORS, POSITION_FACTORS
    from .dispatcher import FUNCTION_HANDLERS, execute_function
    from .tools import TOOLS
    from .validators import validate_weights, validate_year
    from .data_service import DataService, area_scores_from_view, resolve_area, require_area, AreaResolutionError, validate_supported_year, active_position_factors
    from .repository import DataAccessError, DataIntegrityError, Repository
else:
    import functions as f
    from constants import SUPPORTED_FACTORS, POSITION_FACTORS
    from dispatcher import FUNCTION_HANDLERS, execute_function
    from tools import TOOLS
    from validators import validate_weights, validate_year
    from data_service import DataService, area_scores_from_view, resolve_area, require_area, AreaResolutionError, validate_supported_year, active_position_factors
    from repository import DataAccessError, DataIntegrityError, Repository


class FrameworkTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(f, "validate_supported_year", side_effect=validate_year))
        self.enterContext(patch.object(f, "active_position_factors", return_value=list(POSITION_FACTORS)))

    def test_data_tools_reach_repository_and_preserve_access_errors(self) -> None:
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
        }
        with patch(f"{Repository.__module__}.execute_read", side_effect=DataAccessError("Test adapter failure")):
            for name, arguments in calls.items():
                with self.subTest(name=name), self.assertRaisesRegex(DataAccessError, "Test adapter failure"):
                    execute_function(name, arguments)

    def test_frontend_state_has_no_database_backed_invention(self) -> None:
        self.assertIsNone(f.get_ui_state()["selected_area"])

    def test_injected_executor_does_not_use_django_executor(self) -> None:
        with patch(f"{Repository.__module__}.execute_read") as execute:
            self.assertEqual(Repository(lambda sql, parameters: []).years(), [])
            execute.assert_not_called()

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
            ("set_year", {"year": 2042}, {"year": 2042}),
            ("set_active_factors", {"factors": ["housing", "healthcare"]}, {"factors": ["housing", "healthcare"]}),
            ("set_active_factors", {"factors": []}, {"factors": []}),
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
        self.assertEqual(len(SUPPORTED_FACTORS), 8)
        for factor in SUPPORTED_FACTORS:
            with self.subTest(factor=factor):
                with patch.object(f, "get_top_areas", return_value={"areas": []}):
                    self.assertEqual(f.show_top_areas(2042, factor)["actions"][0]["parameters"]["factor"], factor)
                with patch.object(f, "DataService") as service:
                    f.get_area_timeseries("Clayton", factor)
                    service.return_value.timeseries.assert_called_once_with("Clayton", factor)


class QueryIntegrationTests(unittest.TestCase):
    """Execute the SELECT plans against synthetic in-memory relational fixtures.

    SQLite is used only as a test executor for the common SQL subset. Production
    SQL retains MySQL %s placeholders; these tests never import Django or Gemini.
    Fixtures are not Melbourne project data or a production fallback.
    """

    def setUp(self) -> None:
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE timeline_year(year INTEGER, is_projection INTEGER, display_order INTEGER);
            CREATE TABLE region(region_id INTEGER, code TEXT, name TEXT);
            CREATE TABLE suburb(suburb_id INTEGER, sa2_code TEXT, name TEXT, short_name TEXT, lga_name TEXT, region_id INTEGER);
            CREATE TABLE factor(factor_id INTEGER, code TEXT, label TEXT, description TEXT, is_active INTEGER, display_order INTEGER);
            CREATE TABLE position_method(factor_id INTEGER, metric_code TEXT, unit TEXT, position_meaning TEXT, baseline_mode TEXT, baseline_year INTEGER, rationale TEXT);
            CREATE TABLE factor_option(option_id INTEGER, factor_id INTEGER, code TEXT, label TEXT, target_position NUMERIC, match_type TEXT, display_order INTEGER);
            CREATE TABLE suburb_position(suburb_id INTEGER, factor_id INTEGER, year INTEGER, position NUMERIC, raw_value NUMERIC, availability TEXT, quality_flag TEXT, is_extrapolated INTEGER);
            CREATE TABLE preference_set(preference_set_id INTEGER, label TEXT, is_default INTEGER);
            CREATE TABLE preference_weight(preference_set_id INTEGER, factor_id INTEGER, weight_value INTEGER, user_value NUMERIC, option_id INTEGER);
        """)
        self.db.executemany("INSERT INTO timeline_year VALUES (?, ?, ?)", [(2026, 0, 1), (2027, 0, 2), (2042, 1, 3)])
        self.db.execute("INSERT INTO region VALUES (1, 'INNER', 'Inner')")
        self.db.executemany("INSERT INTO suburb VALUES (?, ?, ?, ?, NULL, 1)", [
            (1, "100000001", "Alpha - East", "Alpha"),
            (2, "100000002", "Alpha - West", "Alpha"),
            (3, "100000003", "Beta", "Beta"),
            (4, "100000004", "Sparse", "Sparse"),
        ])
        self.factor_ids = {}
        for i, code in enumerate(sorted(SUPPORTED_FACTORS), 1):
            self.factor_ids[code] = i
            self.db.execute("INSERT INTO factor VALUES (?, ?, ?, ?, 1, ?)", (i, code, code.title(), "Test factor", i))
            self.db.execute("INSERT INTO position_method VALUES (?, ?, ?, ?, ?, ?, ?)", (
                i, code.upper() + "_TEST", "km" if code in ("healthcare", "environment") else "test-unit",
                "Test high end of neutral axis", "per_year" if code == "housing" else "frozen",
                None if code == "housing" else 2026, "Test-only method rationale",
            ))
            if code == "climate":
                continue
            self.db.execute("INSERT INTO factor_option VALUES (?, ?, 'TEST_OPTION', 'Test option', ?, ?, 1)",
                            (i, i, None if code == "housing" else 100, "at_most" if code == "housing" else "closest"))
            for year in (2026, 2027, 2042):
                for area in (1, 2, 3, 4):
                    position = 50
                    raw = 123
                    if code == "housing":
                        position = {1: {2026: 0, 2027: 10, 2042: 60}[year], 2: 80, 3: 40, 4: None}[area]
                        raw = 500
                    elif code == "healthcare":
                        position = {1: 80, 2: 0, 3: 90, 4: 99}[area]
                        raw = -2.5
                    elif code == "environment":
                        raw = -1.25
                    self.db.execute("INSERT INTO suburb_position VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (
                        area, i, year, position, raw,
                        "insufficient_data" if position is None else "available",
                        "modelled" if year == 2042 else ("estimated" if area == 3 else "ok"), year == 2042,
                    ))
        self.db.execute("INSERT INTO preference_set VALUES (1, 'Test default', 1)")
        self.db.execute("INSERT INTO preference_weight VALUES (1, ?, 3, 600, ?)",
                        (self.factor_ids["housing"], self.factor_ids["housing"]))
        # TEST ONLY: emulate the verified view columns from synthetic rows.
        columns = ", ".join(
            f"MAX(CASE WHEN f.code = '{code}' THEN p.position END) AS {code}_pos"
            for code in ("population", "housing", "environment", "green_space", "education", "healthcare", "transport")
        )
        self.db.execute("""
            CREATE VIEW v_suburb_positions AS
            SELECT s.suburb_id, s.sa2_code, s.name AS suburb_name, s.short_name,
                   s.lga_name, r.name AS region, -37.9 AS centroid_lat, 145.1 AS centroid_lon,
                   p.year, """ + columns + """,
                   MAX(CASE WHEN f.code='housing' THEN p.raw_value END) AS housing_rent,
                   SUM(CASE WHEN p.position IS NOT NULL THEN 1 ELSE 0 END) AS factors_available,
                   GROUP_CONCAT(CASE WHEN p.position IS NULL THEN f.code END) AS factors_missing,
                   MAX(p.is_extrapolated) AS any_extrapolated,
                   MAX(CASE WHEN p.quality_flag='estimated' THEN 1 ELSE 0 END) AS any_estimated
            FROM suburb s JOIN region r ON r.region_id=s.region_id
            JOIN suburb_position p ON p.suburb_id=s.suburb_id
            JOIN factor f ON f.factor_id=p.factor_id
            GROUP BY s.suburb_id, p.year
        """)
        self.executed = []
        self.repository = Repository(self.executor)
        patcher = patch.object(f, "DataService", side_effect=lambda: DataService(self.repository))
        patcher.start()
        self.addCleanup(patcher.stop)
        view_patcher = patch.object(f, "area_scores_from_view", side_effect=lambda area, year: area_scores_from_view(area, year, self.repository))
        view_patcher.start()
        self.addCleanup(view_patcher.stop)
        resolution_patcher = patch.object(f, "require_area", side_effect=lambda area: require_area(area, self.repository))
        resolution_patcher.start()
        self.addCleanup(resolution_patcher.stop)
        self.enterContext(patch.object(f, "validate_supported_year", side_effect=lambda year: validate_supported_year(year, self.repository)))
        self.enterContext(patch.object(f, "active_position_factors", side_effect=lambda: active_position_factors(self.repository)))
        self.enterContext(patch.object(self.repository, "frontend_distances", return_value={f"10000000{i}": float(i) for i in range(1, 5)}))

    def executor(self, sql: str, parameters: tuple) -> list[dict]:
        self.assertTrue(sql.lstrip().upper().startswith("SELECT"))
        self.assertEqual(sql.count("%s"), len(parameters))
        self.executed.append((sql, parameters))
        return [dict(row) for row in self.db.execute(sql.replace("%s", "?"), parameters).fetchall()]

    def test_area_profile_uses_verified_view_not_legacy_scores(self) -> None:
        result = f.get_area_scores("alpha - east", 2026)
        self.assertEqual(result["sa2_code"], "100000001")
        self.assertIsNone(result["overall_score"])
        self.assertEqual(result["value_semantics"], "neutral_position")
        self.assertEqual(result["factors"]["housing"], {"position": 0, "raw_value": 500})
        self.assertEqual(result["factors"]["healthcare"], {"position": 80})
        self.assertEqual(len(result["factors"]), 7)
        self.assertFalse(result["data_quality"]["any_extrapolated"])
        self.assertEqual(result["location"]["centroid_lat"], -37.9)
        sql = " ".join(query for query, _ in self.executed)
        self.assertIn("v_suburb_positions", sql)
        self.assertNotIn("suburb_factor_score", sql)
        self.assertNotIn("v_suburb_scores", sql)
        self.assertNotIn("JOIN factor", sql)
        json.dumps(result, allow_nan=False)

    def test_ambiguous_unknown_and_exact_area_resolution(self) -> None:
        for area in ("Alpha", "Unknown", "Alpha' OR 1=1 --"):
            with self.subTest(area=area), self.assertRaises(ValueError):
                f.get_area_scores(area, 2026)
        self.assertEqual(f.get_area_scores("100000001", 2026)["area"], "Alpha - East")
        self.assertEqual(f.get_area_scores(" Beta ", 2026)["area"], "Beta")

    def test_view_resolution_prefers_full_name_over_another_short_name(self) -> None:
        self.db.execute("UPDATE suburb SET short_name='Beta' WHERE suburb_id=1")
        self.assertEqual(f.get_area_scores("Beta", 2042)["sa2_code"], "100000003")
        self.assertEqual(f.get_area_scores(" beta ", 2042)["sa2_code"], "100000003")

    def test_view_resolution_supports_unique_short_name(self) -> None:
        self.db.execute("UPDATE suburb SET name='Beta - South' WHERE suburb_id=3")
        self.assertEqual(f.get_area_scores("Beta", 2042)["area"], "Beta - South")

    def test_shared_resolver_clayton_and_unknown_names(self) -> None:
        self.db.execute("UPDATE suburb SET name='Clayton Central', short_name='Central' WHERE suburb_id=1")
        self.db.execute("UPDATE suburb SET name='Clayton South', short_name='South' WHERE suburb_id=2")
        for query in ("Clayton Central", "100000001", " clayton CENTRAL ", "central", "ton Cent"):
            with self.subTest(query=query):
                result = resolve_area(query, self.repository)
                self.assertEqual(result["status"], "resolved")
                self.assertEqual(result["area"], "Clayton Central")
                self.assertEqual(result["sa2_code"], "100000001")
        result = resolve_area("Clayton", self.repository)
        self.assertEqual(result["status"], "ambiguous")
        self.assertEqual(result["matches"], [
            {"area": "Clayton Central", "sa2_code": "100000001"},
            {"area": "Clayton South", "sa2_code": "100000002"},
        ])
        self.assertIn("Do you mean Clayton Central or Clayton South?", result["message"])
        self.assertEqual(resolve_area("Atlantis", self.repository)["status"], "not_found")

    def test_resolver_priority_and_partial_short_names(self) -> None:
        self.db.execute("UPDATE suburb SET short_name='Beta' WHERE suburb_id=1")
        self.assertEqual(resolve_area("beta", self.repository)["sa2_code"], "100000003")
        self.db.execute("UPDATE suburb SET short_name='pha' WHERE suburb_id=3")
        self.assertEqual(resolve_area("pha", self.repository)["sa2_code"], "100000003")
        self.db.execute("UPDATE suburb SET short_name='Friendly label' WHERE suburb_id=3")
        self.assertEqual(resolve_area("friendly", self.repository)["sa2_code"], "100000003")
        for query in ("%", "_", "' OR 1=1 --"):
            self.assertEqual(resolve_area(query, self.repository)["status"], "not_found")

    def test_all_area_tools_share_ambiguity_without_reading_positions(self) -> None:
        for name, arguments in (
            ("get_area_scores", {"area": "Alpha", "year": 2042}),
            ("compare_areas", {"areas": ["Alpha", "Beta"], "year": 2042}),
            ("get_area_timeseries", {"area": "Alpha"}),
            ("find_similar_areas", {"area": "Alpha", "year": 2042}),
            ("select_area", {"area": "Alpha"}),
        ):
            with self.subTest(name=name), patch.object(self.repository, "positions") as positions, patch.object(self.repository, "area_position") as position:
                result = execute_function(name, arguments)
                self.assertEqual(result["status"], "ambiguous")
                self.assertEqual(len(result["matches"]), 2)
                positions.assert_not_called()
                position.assert_not_called()
        result = execute_function("get_area_scores", {"area": "Atlantis", "year": 2042})
        self.assertEqual(result["status"], "not_found")

    def test_partial_resolution_is_reused_by_data_and_ui_tools(self) -> None:
        self.assertEqual(f.get_area_scores("East", 2042)["sa2_code"], "100000001")
        self.assertEqual(f.get_area_timeseries("East")["sa2_code"], "100000001")
        comparison = f.compare_areas(["East", "Beta"], 2042)
        self.assertEqual(comparison["areas"][0]["sa2_code"], "100000001")
        for arguments in ({"area": "East"}, {"sa2_code": "100000001"}, {"area": "East", "sa2_code": "100000001"}):
            self.assertEqual(f.select_area(**arguments)["parameters"], {"area": "Alpha - East", "sa2_code": "100000001"})
        with self.assertRaises(ValueError):
            f.select_area("Beta", "100000001")
        with self.assertRaises(AreaResolutionError):
            f.select_area("Alpha")

    def test_view_preserves_nulls_rent_and_quality_summaries(self) -> None:
        result = f.get_area_scores("Sparse", 2042)
        self.assertIsNone(result["factors"]["housing"]["position"])
        self.assertEqual(result["factors"]["housing"]["raw_value"], 500)
        self.assertEqual(result["data_quality"]["factors_available"], 6)
        self.assertEqual(result["data_quality"]["factors_missing"], "housing")
        self.assertTrue(result["data_quality"]["any_extrapolated"])
        self.assertTrue(f.get_area_scores("Beta", 2026)["data_quality"]["any_estimated"])
        self.assertFalse(result["data_quality"]["any_estimated"])

    def test_view_known_area_with_missing_year_has_clear_error(self) -> None:
        self.db.execute("DELETE FROM suburb_position WHERE suburb_id=3 AND year=2042")
        with self.assertRaisesRegex(ValueError, "No iteration 3 data"):
            f.get_area_scores("Beta", 2042)

    def test_view_queries_bind_names_codes_and_years(self) -> None:
        payload = "Beta' OR 1=1 --"
        self.assertEqual(self.repository.area_position_candidates(payload), [])
        sql, parameters = self.executed[-1]
        self.assertNotIn(payload, sql)
        self.assertEqual(parameters, (payload, payload, payload))
        self.repository.area_position("100000003", 2042)
        sql, parameters = self.executed[-1]
        self.assertNotIn("100000003", sql)
        self.assertEqual(parameters, ("100000003", 2042))

    def test_view_duplicate_or_wrong_scope_rows_are_rejected(self) -> None:
        rows = self.repository.area_position("100000003", 2042)
        for returned in (rows + rows, [{**rows[0], "year": 2026}], [{**rows[0], "suburb_id": 999}]):
            with self.subTest(returned=returned), patch.object(self.repository, "area_position", return_value=returned):
                with self.assertRaises(DataIntegrityError):
                    f.get_area_scores("Beta", 2042)

    def test_view_decimal_positions_and_null_rent_are_json_safe(self) -> None:
        row = self.repository.area_position("100000003", 2042)[0]
        row.update(housing_pos=Decimal("0.00"), housing_rent=None,
                   centroid_lat=Decimal("-37.900000"), centroid_lon=None)
        with patch.object(self.repository, "area_position", return_value=[row]):
            result = f.get_area_scores("Beta", 2042)
        self.assertEqual(result["factors"]["housing"], {"position": 0, "raw_value": None})
        self.assertIsNone(result["location"]["centroid_lon"])
        json.dumps(result, allow_nan=False)

    def test_actual_timeline_and_active_factors_are_validated(self) -> None:
        for year in (2025, 2053, 2032):
            with self.subTest(year=year), self.assertRaises(ValueError):
                f.get_area_scores("Beta", year)
        self.db.execute("UPDATE factor SET is_active=0 WHERE code='healthcare'")
        with self.assertRaisesRegex(ValueError, "not active"):
            f.get_top_areas(2026, "healthcare")
        with self.assertRaisesRegex(ValueError, "not active"):
            f.get_change_rankings(2026, 2042, "healthcare")

    def test_comparison_alias_and_duplicate_resolution(self) -> None:
        result = f.compare_areas(["100000001", "Beta"], 2026, ["schools"])
        self.assertEqual(result["factors_used"], ["education"])
        self.assertEqual(len(result["areas"]), 2)
        with self.assertRaises(ValueError):
            f.compare_areas(["100000001", "Alpha - East"], 2026)
        with self.assertRaises(ValueError):
            f.compare_areas(["Beta", "Sparse"], 2026, ["schools", "education"])

    def test_timeseries_preserves_missing_rows_and_projection_flags(self) -> None:
        self.db.execute("DELETE FROM suburb_position WHERE suburb_id=1 AND factor_id=? AND year=2027",
                        (self.factor_ids["housing"],))
        result = f.get_area_timeseries("Alpha - East", "housing")
        self.assertEqual([row["year"] for row in result["series"]], [2026, 2027, 2042])
        self.assertEqual(result["series"][0]["position"], 0)
        self.assertEqual(result["series"][1]["availability"], "unavailable")
        self.assertIsNone(result["series"][1]["position"])
        self.assertFalse(result["series"][1]["data_quality"]["any_extrapolated"])
        self.assertTrue(result["series"][2]["data_quality"]["any_extrapolated"])
        self.assertTrue(result["series"][2]["is_projection"])
        self.assertFalse(result["series"][2]["data_quality"]["any_estimated"])
        overall = f.get_area_timeseries("Beta")
        self.assertTrue(all(row["score"] is None for row in overall["series"]))

    def test_search_inclusive_bounds_excludes_all_missing_selected_factors(self) -> None:
        result = f.search_areas(2026, {"housing": {"min": 0, "max": 40}}, ["housing", "healthcare"])
        self.assertEqual([row["area"] for row in result["matches"]], ["Alpha - East", "Beta"])
        self.assertEqual(result["excluded_incomplete_count"], 1)
        result = f.search_areas(2026, {"healthcare": {"min": 90}}, ["housing"])
        self.assertEqual([row["area"] for row in result["matches"]], ["Beta"])
        self.assertEqual(f.search_areas(2026, {"housing": {"min": 99}}, ["housing"])["matches"], [])
        maximum = f.search_areas(2026, {"housing": {"max": 40}}, ["housing"])
        self.assertEqual([row["sa2_code"] for row in maximum["matches"]], ["100000001", "100000003"])

    def test_top_is_explicitly_neutral_and_has_stable_ties(self) -> None:
        self.db.execute("UPDATE suburb_position SET position=80 WHERE suburb_id=3 AND factor_id=? AND year=2026",
                        (self.factor_ids["housing"],))
        result = f.get_top_areas(2026, "housing", 2)
        self.assertEqual([row["sa2_code"] for row in result["areas"]], ["100000002", "100000003"])
        self.assertFalse(result["is_preference_ranking"])
        self.assertEqual(result["excluded_incomplete_count"], 1)
        self.assertEqual(f.get_top_areas(2026)["status"], "methodology_unavailable")

    def test_changes_require_both_endpoints_and_distinguish_semantics(self) -> None:
        result = f.get_change_rankings(2026, 2042, "housing", direction="increase")
        self.assertEqual(len(result["areas"]), 1)
        self.assertEqual(result["areas"][0]["position_change"], 60)
        self.assertEqual(result["excluded_incomplete_count"], 1)
        self.assertEqual(f.get_change_rankings(2026, 2042, "housing")["effective_direction"], "increase")
        self.assertEqual(f.get_change_rankings(2026, 2042, "housing", direction="decrease")["areas"], [])
        with self.assertRaises(ValueError):
            f.get_change_rankings(2042, 2026, "housing")

    def test_recommendations_use_frontend_weights_and_exclude_missing_factors(self) -> None:
        weights = {"housing": 2.5, "healthcare": 1}
        result = f.recommend_areas(2026, weights)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["eligible_area_count"], 3)
        self.assertEqual(result["excluded_incomplete_count"], 1)
        self.assertEqual([row["recommendation_score"] for row in result["recommendations"]], [57, 54, 23])
        self.assertEqual(weights, {"housing": 2.5, "healthcare": 1})
        self.assertEqual(result["effective_weights"], {"housing": 2.5 / 3.5, "healthcare": 1 / 3.5})
        self.assertEqual(f.recommend_areas(2026, weights, ["housing"])["eligible_area_count"], 4)
        for kwargs in ({"weights": {}}, {"weights": {"housing": 0}},
                       {"weights": {"housing": 1}, "excluded_factors": ["housing"]}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                f.recommend_areas(2026, **kwargs)

    def test_similarity_uses_deterministic_euclidean_distance(self) -> None:
        result = f.find_similar_areas("Beta", 2026, ["housing"])
        self.assertEqual(result["eligible_area_count"], 2)
        self.assertEqual([row["distance"] for row in result["similar_areas"]], [40, 40])
        self.assertEqual([row["sa2_code"] for row in result["similar_areas"]], ["100000001", "100000002"])
        self.assertEqual(result["status"], "ok")
        self.assertTrue(result["reference_complete"])
        self.assertEqual(f.find_similar_areas("Sparse", 2026, ["housing"])["eligible_area_count"], 0)

    def test_metadata_uses_actual_rows_and_preserves_empty_options(self) -> None:
        result = f.get_data_metadata()
        self.assertEqual(result["available_years"], [2026, 2027, 2042])
        self.assertEqual(result["geographic_scope"]["area_count"], 4)
        self.assertIn("climate", result["available_factors"])
        climate = next(row for row in result["factor_definitions"] if row["code"] == "climate")
        self.assertFalse(climate["has_options"])
        self.assertEqual(len(result["preference_config"]["options"]), 7)
        self.assertEqual(result["preference_config"]["default_preferences"][0]["user_value"], 600)
        self.assertNotIn("areas", f.get_data_metadata("available_years"))
        self.assertTrue(any(row["availability"] == "insufficient_data" for row in result["data_availability"]))
        json.dumps(result, allow_nan=False)
        with self.assertRaises(ValueError):
            f.get_data_metadata("unknown")

    def test_parameterisation_and_empty_filters(self) -> None:
        payload = "housing') OR 1=1 --"
        self.assertEqual(self.repository.positions([2026], [1], [payload]), [])
        sql, parameters = self.executed[-1]
        self.assertNotIn(payload, sql)
        self.assertIn(payload, parameters)
        count = len(self.executed)
        self.assertEqual(self.repository.positions([], [1], ["housing"]), [])
        self.assertEqual(self.repository.positions([2026], [], ["housing"]), [])
        self.assertEqual(len(self.executed), count)

    def test_decimals_nulls_and_invalid_data(self) -> None:
        service = DataService(self.repository)
        config = service.factor_lookup["healthcare"]
        row = {"position": Decimal("0"), "raw_value": Decimal("-2.5"), "availability": "available",
               "quality_flag": "estimated", "is_extrapolated": 0}
        detail = service.factor_value(config, row)
        self.assertEqual(detail["position"], 0)
        self.assertEqual(detail["raw_value"], 2.5)
        json.dumps(detail, allow_nan=False)
        for edits in ({"position": Decimal("NaN")}, {"position": -1}, {"position": None},
                      {"position": "42"}, {"availability": "insufficient_data"},
                      {"availability": "unknown"}, {"quality_flag": "invented"}, {"is_extrapolated": 2}):
            with self.subTest(edits=edits), self.assertRaises(DataIntegrityError):
                service.factor_value(config, {**row, **edits})

    def test_duplicate_fact_rows_fail_instead_of_max_aggregation(self) -> None:
        rows = self.repository.position_profiles([2026], ["100000001"])
        with patch.object(self.repository, "position_profiles", return_value=rows + rows), self.assertRaisesRegex(DataIntegrityError, "Duplicate"):
            DataService(self.repository).area_scores("Alpha - East", 2026)

    def test_adapter_failures_are_sanitised_not_empty_results(self) -> None:
        def broken(sql: str, parameters: tuple) -> list[dict]:
            raise RuntimeError("secret database password")
        with self.assertRaises(DataAccessError) as error:
            Repository(broken).years()
        self.assertNotIn("secret", str(error.exception))
        self.assertIsNone(error.exception.__cause__)
        self.assertTrue(error.exception.__suppress_context__)
        for rows in (None, [(1, 2)], [{"wrong_column": 1}]):
            with self.subTest(rows=rows), self.assertRaises(DataIntegrityError):
                DataService(Repository(lambda sql, parameters: rows))

    def test_invalid_metadata_is_not_reported_as_verified(self) -> None:
        self.db.execute("UPDATE preference_weight SET weight_value=9")
        with self.assertRaisesRegex(DataIntegrityError, "preference weight"):
            f.get_data_metadata("preference_config")
        self.db.execute("UPDATE preference_weight SET weight_value=3")
        self.db.execute("UPDATE factor_option SET target_position=33 WHERE match_type='closest'")
        with self.assertRaisesRegex(DataIntegrityError, "target position"):
            f.get_data_metadata("preference_config")

    def test_absent_legacy_climate_is_unavailable_not_zero(self) -> None:
        result = f.get_area_timeseries("Beta", "climate")
        self.assertTrue(all(row["availability"] == "unavailable" for row in result["series"]))
        self.assertTrue(all(row["position"] is None for row in result["series"]))
        self.assertEqual(f.get_top_areas(2026, "climate")["areas"], [])

    def test_declines_and_missing_endpoint_are_handled(self) -> None:
        self.db.execute("UPDATE suburb_position SET position=20 WHERE suburb_id=2 AND factor_id=? AND year=2042",
                        (self.factor_ids["housing"],))
        result = f.get_change_rankings(2026, 2042, "housing", direction="decrease")
        self.assertEqual(result["areas"][0]["position_change"], -60)
        self.db.execute("DELETE FROM suburb_position WHERE suburb_id=2 AND factor_id=? AND year=2042",
                        (self.factor_ids["housing"],))
        result = f.get_change_rankings(2026, 2042, "housing", direction="decrease")
        self.assertEqual(result["areas"], [])

    def test_change_ordering_and_legacy_aliases_remain_numerical(self):
        self.db.execute("UPDATE suburb_position SET position=90 WHERE suburb_id=3 AND factor_id=? AND year=2042",
                        (self.factor_ids["housing"],))
        increasing = f.get_change_rankings(2026, 2042, "housing", direction="improvement")
        self.assertEqual([row["delta"] for row in increasing["areas"]], [60, 50])
        self.assertEqual(increasing["semantics"], "neutral_position_change")
        self.db.execute("UPDATE suburb_position SET position=10 WHERE suburb_id IN (2,3) AND factor_id=? AND year=2042",
                        (self.factor_ids["housing"],))
        decreasing = f.get_change_rankings(2026, 2042, "housing", direction="decline")
        self.assertEqual([row["delta"] for row in decreasing["areas"]], [-70, -30])
        self.assertEqual(decreasing["effective_direction"], "decrease")

    def test_comparison_and_rankings_use_batched_verified_view_profiles(self):
        result = f.compare_areas(["East", "Beta"], 2042, ["housing"])
        self.assertEqual(result["factors_compared"], ["housing"])
        self.assertEqual(set(result["areas"][0]["factors"]), {"housing"})
        self.assertTrue(result["areas"][0]["data_quality"]["any_extrapolated"])
        self.assertEqual(result["areas"][0]["factors"]["housing"]["raw_value"], 500)
        self.assertEqual(result["areas"][0]["data_quality"]["factors_available"], 7)
        batches = [sql for sql, _ in self.executed if "WHERE year IN" in sql]
        self.assertEqual(len(batches), 1)
        self.assertFalse(any("FROM suburb_position" in sql for sql, _ in self.executed))

    def test_missing_year_row_preserves_unknown_quality_and_no_fabricated_years(self):
        self.db.execute("DELETE FROM suburb_position WHERE suburb_id=3 AND year=2027")
        result = f.get_area_timeseries("Beta", "housing")
        self.assertEqual([row["year"] for row in result["series"]], [2026, 2027, 2042])
        missing = result["series"][1]
        self.assertIsNone(missing["position"])
        self.assertIsNone(missing["data_quality"]["any_estimated"])
        self.assertEqual(missing["availability"], "not_recorded")

    def test_similarity_multiple_axes_and_incomplete_reference(self):
        import math
        result = f.find_similar_areas("Beta", 2026, ["housing", "healthcare"])
        self.assertEqual(result["factors_used"], ["housing", "healthcare"])
        self.assertEqual(result["similar_areas"][0]["sa2_code"], "100000001")
        self.assertAlmostEqual(result["similar_areas"][0]["distance"], math.sqrt(40 ** 2 + 10 ** 2))
        self.assertNotIn("100000003", [row["sa2_code"] for row in result["similar_areas"]])
        self.assertEqual(result["excluded_incomplete_count"], 1)
        incomplete = f.find_similar_areas("Sparse", 2026, ["housing"])
        self.assertEqual(incomplete["status"], "insufficient_reference_data")
        self.assertEqual(incomplete["similar_areas"], [])

    def test_recommendation_weight_exclusions_ties_and_missing_metadata(self):
        result = f.recommend_areas(2026, {"housing": 5, "healthcare": 3}, ["housing"])
        self.assertEqual(result["weights_used"], {"healthcare": 3})
        self.assertEqual(result["effective_weights"], {"healthcare": 1})
        self.assertEqual(result["recommendations"][0]["recommendation_score"], 99)
        self.assertTrue(all(row["overall_score"] is None for row in result["recommendations"]))
        with patch.object(self.repository, "frontend_distances", return_value={"100000001": 20, "100000002": 10}):
            tied = f.recommend_areas(2026, {"transport": 1})
        self.assertEqual([row["sa2_code"] for row in tied["recommendations"]], ["100000002", "100000001"])
        self.assertEqual(tied["excluded_missing_distance_count"], 2)
        for weight in (0.5, 6, 50):
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                f.recommend_areas(2026, {"housing": weight})

    def test_year_factor_ui_validation_and_deduplication_against_database(self):
        self.assertEqual(f.set_year(2042)["parameters"], {"year": 2042})
        with self.assertRaises(ValueError):
            f.set_year(2032)
        self.assertEqual(f.set_active_factors(["schools", "education", "housing", "housing"])["parameters"]["factors"], ["education", "housing"])
        self.db.execute("UPDATE factor SET is_active=0 WHERE code='housing'")
        with self.assertRaises(ValueError):
            f.set_active_factors(["housing"])
        self.assertEqual(f.set_active_factors([])["parameters"]["factors"], [])

    def test_show_top_reuses_ranking_and_does_not_invent_overall(self):
        result = f.show_top_areas(2026, "healthcare", 2)
        self.assertEqual(result["data"], f.get_top_areas(2026, "healthcare", 2))
        self.assertEqual(result["actions"][0]["action"], "show_top_areas")
        self.assertEqual(f.show_top_areas(2026)["actions"], [])

    def test_metadata_aliases_and_neutral_semantics(self):
        self.assertEqual(f.get_data_metadata("years")["available_years"], [2026, 2027, 2042])
        self.assertIn("factor_definitions", f.get_data_metadata("factors"))
        self.assertFalse(f.get_data_metadata("position_semantics")["position_semantics"]["higher_is_better"])
        self.assertIn("Euclidean", f.get_data_metadata("methodology")["methodology"]["similarity"])
        self.assertNotIn("climate", f.get_data_metadata("factors")["position_factors"])

    def test_ec2_validation_helper_runs_all_data_tools_against_offline_fixture(self):
        if __package__:
            from .test_all_functions_rds import DATA_TOOLS, inputs, run_tool
        else:
            self.skipTest("The EC2 helper runs as an ai_assistant package module.")
        with patch(f"{Repository.__module__}.execute_read", side_effect=self.repository.executor):
            seed = inputs()
            self.assertEqual(seed["years"], [2026, 2027, 2042])
            self.assertEqual(seed["year"], 2042)
            for name in DATA_TOOLS:
                with self.subTest(tool=name):
                    result = run_tool(name, seed)
                    self.assertEqual(result["function"], name)
                    json.dumps(result, allow_nan=False)

    def test_limits_area_counts_and_injection_strings_fail_validation(self):
        with self.assertRaises(ValueError):
            f.compare_areas(["Beta"] * 21, 2026)
        with self.assertRaises(ValueError):
            f.get_top_areas(2026, "housing", 101)
        with self.assertRaises(ValueError):
            f.search_areas(2026, {"housing OR 1=1": {"min": 0}})


if __name__ == "__main__":
    unittest.main()
