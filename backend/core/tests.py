from decimal import Decimal
from unittest import TestCase
from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APISimpleTestCase

from .about_v3_content import ABOUT_V3_CONTENT
from .area_data import get_area_records
from .homepage_content import (
    ITERATION_2_FACTOR_KEYS,
    ITERATION_2_HOME_PAGE_CONTENT,
    ITERATION_3_FACTOR_KEYS,
    ITERATION_3_HOME_PAGE_CONTENT,
)
from .liveability_constants import CALCULATION_YEARS, MOCK_NOTICE, SUPPORTED_YEARS
from .liveability_service import (
    calculate_liveability_for_supported_years,
    calculate_weighted_average,
    get_factor_score_lookup,
    MissingFactorScoreError,
)
from .liveability_v2_content import (
    LIVEABILITY_V2_CONFIG,
    LIVEABILITY_V2_FACTOR_KEYS,
    LIVEABILITY_V2_INFO,
    LiveabilityV2ContentError,
)
from .liveability_v2_service import (
    get_liveability_v2_factor_score_lookup,
    get_liveability_v2_scores,
)
from .liveability_v3_content import (
    LIVEABILITY_V3_FACTOR_KEYS,
    LiveabilityV3ContentError,
    get_liveability_v3_config as get_liveability_v3_static_config,
)
from .liveability_v3_service import (
    LiveabilityV3DataSourceError,
    build_liveability_v3_position_lookup,
    build_liveability_v3_positions,
    get_liveability_v3_config as get_liveability_v3_database_config,
    get_liveability_v3_position_rows,
    get_liveability_v3_preference_options,
)


VALID_WEIGHTS = {
    "population": 3,
    "housing": 3,
    "climate": 3,
}

MOCK_DB_FACTOR_SCORES = {
    "population": Decimal("48.0"),
    "housing": Decimal("64.24"),
    "climate": Decimal("81.06"),
}

MOCK_V2_DB_FACTOR_SCORES = {
    "population": Decimal("48.0"),
    "housing": Decimal("64.24"),
    "climate": Decimal("81.06"),
    "healthcare": Decimal("76.5"),
    "schools": Decimal("71.2"),
    "green_space": Decimal("83.4"),
}

EXPECTED_LIVEABILITY_V3_INFO = {
    "title": "Map Guide",
    "subtitle": "Find an area that fits what matters to you.",
    "getting_started": {
        "title": "Start here",
        "steps": [
            {
                "key": "choose_factors",
                "title": "Choose what matters",
                "description": "Select the liveability factors you care about.",
            },
            {
                "key": "set_preferences",
                "title": "Tell us what suits you",
                "description": (
                    "Adjust your preferences, importance and optional limits."
                ),
            },
            {
                "key": "explore_results",
                "title": "Explore your matches",
                "description": (
                    "Use the map, Top 5 and Compare Areas to explore your results."
                ),
            },
        ],
    },
    "map_guide": {
        "title": "Reading the map",
        "states": [
            {
                "key": "excluded",
                "label": "Outside preferred range",
                "description": (
                    "This area falls outside one of your optional limits and is "
                    "excluded from your ranking."
                ),
            },
            {
                "key": "no_data",
                "label": "No Data",
                "description": (
                    "Required information is unavailable, so a personalised result "
                    "cannot be calculated."
                ),
            },
            {
                "key": "recommended",
                "label": "Recommended",
                "description": "One of your Top 5 highest-ranked matches.",
            },
        ],
    },
    "match_explainer": {
        "title": "What does match mean?",
        "summary": "A higher match means an area is closer to what you selected.",
        "details": [
            "Each selected factor is compared with your preference.",
            (
                "Importance controls how strongly each factor contributes to your "
                "personalised liveability result."
            ),
            "No Data is not treated as zero and does not reduce an area's score.",
        ],
    },
    "future_projection": {
        "title": "Future projections",
        "summary": (
            "Future results are projections based on available data and assumptions. "
            "They are not guaranteed outcomes."
        ),
    },
    "factors": [
        {
            "key": "population",
            "label": "Population",
            "description": "How dense you prefer an area to be.",
        },
        {
            "key": "housing",
            "label": "Housing",
            "description": "How well weekly rent fits your preferred budget.",
        },
        {
            "key": "environment",
            "label": "Environment",
            "description": "How close you prefer to be to the beach.",
        },
        {
            "key": "green_space",
            "label": "Green Space",
            "description": "How much nearby green space you prefer.",
        },
        {
            "key": "education",
            "label": "Education",
            "description": "How much access to nearby schools you prefer.",
        },
        {
            "key": "healthcare",
            "label": "Healthcare",
            "description": "How close you prefer to be to a hospital.",
        },
        {
            "key": "transport",
            "label": "Transport",
            "description": "How much public transport access you prefer.",
        },
    ],
}


def to_float_or_none(score):
    if score is None:
        return None

    return float(score)


def build_mock_factor_score_rows():
    return [
        (
            area_record["sa2_code"],
            year,
            MOCK_DB_FACTOR_SCORES["population"],
            MOCK_DB_FACTOR_SCORES["housing"],
            MOCK_DB_FACTOR_SCORES["climate"],
        )
        for area_record in get_area_records()
        for year in CALCULATION_YEARS
    ]


def build_mock_factor_score_lookup(rows=None):
    return {
        (str(sa2_code), int(year)): {
            "population": to_float_or_none(population_score),
            "housing": to_float_or_none(housing_score),
            "climate": to_float_or_none(climate_score),
        }
        for (
            sa2_code,
            year,
            population_score,
            housing_score,
            climate_score,
        ) in (rows or build_mock_factor_score_rows())
    }


def build_mock_v2_factor_score_rows():
    return [
        (
            "206011106",
            2026,
            factor_key,
            MOCK_V2_DB_FACTOR_SCORES[factor_key],
        )
        for factor_key in LIVEABILITY_V2_FACTOR_KEYS
    ]


def build_mock_v2_year_results():
    factor_scores = {
        factor_key: float(score)
        for factor_key, score in MOCK_V2_DB_FACTOR_SCORES.items()
    }

    return [
        {
            "year": year,
            "data_type": "current" if year == 2026 else "projection",
            "areas": [
                {
                    "sa2_code": "206011106",
                    "name": "Brunswick East",
                    "factor_scores": factor_scores.copy(),
                },
            ],
        }
        for year in SUPPORTED_YEARS
    ]


def build_mock_v3_position_rows():
    return [
        {
            "sa2_code": "206011106",
            "year": 2026,
            "factor_key": factor_key,
            "position": 0 if factor_key == "population" else 50,
            "value": {
                "population": 0,
                "housing": 520,
                "environment": -8.2,
                "green_space": 14.5,
                "education": 7.1,
                "healthcare": -2.6,
                "transport": 340,
            }[factor_key],
            "availability": "available",
            "quality_flag": "estimated" if factor_key == "housing" else "ok",
            "is_extrapolated": factor_key == "transport",
        }
        for factor_key in LIVEABILITY_V3_FACTOR_KEYS
    ]


def build_mock_v3_position_db_rows():
    return [
        (
            row["sa2_code"],
            "Brunswick East",
            row["year"],
            row["factor_key"],
            row["value"],
            row["position"],
            row["availability"],
            row["quality_flag"],
            row["is_extrapolated"],
        )
        for row in build_mock_v3_position_rows()
    ]


def build_mock_v3_preference_rows():
    return [
        (
            factor_key,
            "near" if factor_key in {"environment", "healthcare"} else "high",
            "Near" if factor_key in {"environment", "healthcare"} else "High",
            1,
            Decimal("75.5"),
        )
        for factor_key in (
            "transport",
            "education",
            "environment",
            "green_space",
            "healthcare",
        )
    ]


def build_mock_v3_config():
    options = {
        factor_key: []
        for factor_key in (
            "environment",
            "green_space",
            "education",
            "healthcare",
            "transport",
        )
    }
    for factor_code, option_code, option_label, option_order, target_position in (
        build_mock_v3_preference_rows()
    ):
        options[factor_code].append({
            "key": option_code,
            "label": option_label,
            "order": option_order,
            "target_position": float(target_position),
            "user_value": None,
        })

    return get_liveability_v3_static_config(options)


def build_mock_v3_year_results():
    area_records = [
        {"sa2_code": "206011106", "name": "Brunswick East"},
    ]
    return build_liveability_v3_positions(
        build_mock_v3_position_rows(),
        area_records=area_records,
    )


class HomeApiTests(APISimpleTestCase):
    def test_home_endpoint_returns_success_response(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertIn("data", response.data)

    def test_home_endpoint_returns_all_top_level_fields(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(
            list(response.data["data"]),
            [
                "project_name",
                "data_label",
                "start_year",
                "end_year",
                "hero",
                "dimensions",
                "tutorial",
                "discovery_cards",
            ],
        )
        self.assertEqual(response.data["data"]["end_year"], 2052)

    def test_home_endpoint_returns_dimensions_in_order(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.data["data"]["dimensions"],
            [
                {
                    "key": "population",
                    "label": "Population & growth",
                },
                {
                    "key": "housing",
                    "label": "Housing",
                },
                {
                    "key": "climate",
                    "label": "Climate & environment",
                },
            ],
        )

    def test_home_endpoint_returns_tutorial_steps_in_order(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.data["data"]["tutorial"]["steps"],
            [
                "Adjust requirements",
                "Choose a year",
                "Select an area",
            ],
        )

    def test_home_endpoint_media_url_is_empty_string(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.data["data"]["tutorial"]["media_url"], "")

    def test_home_endpoint_returns_discovery_cards_in_order(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(
            response.data["data"]["discovery_cards"],
            [
                {
                    "order": 1,
                    "title": "Find areas that fit you",
                    "description": (
                        "Set your requirements to explore Melbourne areas "
                        "that match your priorities."
                    ),
                },
                {
                    "order": 2,
                    "title": "Understand each area",
                    "description": (
                        "Compare population, housing and climate conditions "
                        "across Melbourne."
                    ),
                },
                {
                    "order": 3,
                    "title": "Look ahead to 2050",
                    "description": (
                        "Explore how Melbourne’s liveability conditions are "
                        "projected to change toward 2050."
                    ),
                },
            ],
        )

    def test_home_endpoint_rejects_non_get_method(self):
        response = self.client.post(reverse("home"), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_repeated_home_get_requests_do_not_mutate_content(self):
        first_response = self.client.get(reverse("home"))
        first_response.data["data"]["dimensions"][0]["label"] = "Changed"
        first_response.data["data"]["tutorial"]["steps"].append("Changed")

        second_response = self.client.get(reverse("home"))

        self.assertEqual(
            second_response.data["data"]["dimensions"][0]["label"],
            "Population & growth",
        )
        self.assertEqual(
            second_response.data["data"]["tutorial"]["steps"],
            [
                "Adjust requirements",
                "Choose a year",
                "Select an area",
            ],
        )


class HomeV2ApiTests(APISimpleTestCase):
    def test_home_v2_endpoint_returns_exact_contract_data(self):
        response = self.client.get(reverse("home-v2"))

        self.assertEqual(response.data["data"], ITERATION_2_HOME_PAGE_CONTENT)

    def test_home_v2_endpoint_returns_success_response(self):
        response = self.client.get(reverse("home-v2"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertIn("data", response.data)

    def test_home_v2_endpoint_returns_all_top_level_sections(self):
        response = self.client.get(reverse("home-v2"))

        self.assertEqual(
            list(response.data["data"]),
            [
                "project_name",
                "hero",
                "factors",
                "why_liveability",
                "priorities_demo",
                "how_it_works",
                "timeline",
                "transparency",
                "final_cta",
            ],
        )

    def test_home_v2_endpoint_returns_six_factors_in_order(self):
        response = self.client.get(reverse("home-v2"))
        factors = response.data["data"]["factors"]

        self.assertEqual(len(factors), 6)
        self.assertEqual(
            [factor["key"] for factor in factors],
            list(ITERATION_2_FACTOR_KEYS),
        )

    def test_home_v2_factor_fields_match_contract(self):
        response = self.client.get(reverse("home-v2"))

        for factor in response.data["data"]["factors"]:
            with self.subTest(factor=factor["key"]):
                self.assertEqual(
                    list(factor),
                    [
                        "key",
                        "label",
                        "short_description",
                        "description",
                        "order",
                    ],
                )

    def test_home_v2_timeline_years_match_supported_years(self):
        response = self.client.get(reverse("home-v2"))

        self.assertEqual(
            [
                timeline_year["year"]
                for timeline_year in response.data["data"]["timeline"]["years"]
            ],
            [
                2026,
                2027,
                2032,
                2037,
                2042,
                2047,
                2052,
            ],
        )

    def test_home_v2_cta_routes_are_correct(self):
        response = self.client.get(reverse("home-v2"))
        data = response.data["data"]

        self.assertEqual(data["hero"]["primary_cta"]["route"], "/today")
        self.assertEqual(data["hero"]["secondary_cta"]["route"], "/projection")
        self.assertEqual(
            data["priorities_demo"]["result"]["cta"]["route"],
            "/today",
        )
        self.assertEqual(data["timeline"]["actions"][0]["route"], "/today")
        self.assertEqual(data["timeline"]["actions"][1]["route"], "/projection")
        self.assertEqual(data["final_cta"]["primary_cta"]["route"], "/today")
        self.assertEqual(data["final_cta"]["secondary_cta"]["route"], "/projection")

    def test_home_v2_interval_values_are_correct(self):
        response = self.client.get(reverse("home-v2"))
        data = response.data["data"]

        self.assertEqual(
            data["priorities_demo"]["tutorial"]["demo_interval_ms"],
            3000,
        )
        self.assertEqual(data["timeline"]["animation_interval_ms"], 1200)

    def test_home_v2_endpoint_rejects_non_get_method_using_error_format(self):
        response = self.client.post(reverse("home-v2"), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertFalse(response.data["success"])
        self.assertEqual(
            response.data["error"]["status"],
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertIn("details", response.data["error"])


class HomeV3ApiTests(APISimpleTestCase):
    def test_home_v3_endpoint_returns_exact_contract_data(self):
        response = self.client.get(reverse("home-v3"))

        self.assertEqual(response.data["data"], ITERATION_3_HOME_PAGE_CONTENT)

    def test_home_v3_endpoint_returns_success_response(self):
        response = self.client.get(reverse("home-v3"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertIn("data", response.data)

    def test_home_v3_endpoint_returns_all_top_level_sections(self):
        response = self.client.get(reverse("home-v3"))
        sections = [
            "hero",
            "factors",
            "find_my_fit",
            "ai_assistant",
            "exploration",
            "timeline",
            "results_guide",
            "final_cta",
        ]

        self.assertEqual(
            list(response.data["data"]),
            ["project_name", "page", *sections],
        )
        self.assertEqual(response.data["data"]["page"]["section_order"], sections)

    def test_home_v3_endpoint_returns_seven_factors_in_order(self):
        response = self.client.get(reverse("home-v3"))
        factors = response.data["data"]["factors"]["items"]

        self.assertEqual(len(factors), 7)
        self.assertEqual(
            [factor["key"] for factor in factors],
            list(ITERATION_3_FACTOR_KEYS),
        )

    def test_home_v3_factor_fields_match_contract(self):
        response = self.client.get(reverse("home-v3"))

        for factor in response.data["data"]["factors"]["items"]:
            with self.subTest(factor=factor["key"]):
                self.assertEqual(
                    list(factor),
                    [
                        "key",
                        "label",
                        "short_description",
                        "description",
                        "order",
                    ],
                )

    def test_home_v3_timeline_years_match_supported_years(self):
        response = self.client.get(reverse("home-v3"))

        self.assertEqual(
            [
                (timeline_year["year"], timeline_year["type"])
                for timeline_year in response.data["data"]["timeline"]["years"]
            ],
            [
                (2026, "current"),
                (2027, "projection"),
                (2032, "projection"),
                (2037, "projection"),
                (2042, "projection"),
                (2047, "projection"),
                (2052, "projection"),
            ],
        )

    def test_home_v3_ai_assistant_uses_current_application_context(self):
        response = self.client.get(reverse("home-v3"))
        assistant = response.data["data"]["ai_assistant"]

        self.assertIn("explain results", assistant["description"])
        self.assertIn("refine your priorities", assistant["description"])
        self.assertIn("guide your next step", assistant["description"])
        self.assertIn("current preferences", assistant["capabilities"][1]["description"])
        self.assertIn("explain recommended areas", assistant["capabilities"][1]["description"])

    def test_home_v3_results_guide_explains_exclusions_and_missing_data(self):
        response = self.client.get(reverse("home-v3"))
        guide = response.data["data"]["results_guide"]

        self.assertEqual(
            [(state["key"], state["label"]) for state in guide["states"][-2:]],
            [
                ("outside_preferred_range", "Outside preferred range"),
                ("no_data", "No Data"),
            ],
        )
        self.assertEqual(
            guide["outside_preferred_range_note"],
            "Outside preferred range means an optional hard limit excluded the area from ranking.",
        )
        self.assertEqual(
            guide["no_data_note"],
            "No Data means required information is unavailable. It does not mean zero.",
        )

    def test_home_v3_cta_routes_are_correct(self):
        response = self.client.get(reverse("home-v3"))
        data = response.data["data"]

        self.assertEqual(data["hero"]["primary_cta"]["route"], "/today")
        self.assertEqual(data["hero"]["secondary_cta"]["route"], "/projection")
        self.assertEqual(data["timeline"]["actions"][0]["route"], "/today")
        self.assertEqual(data["timeline"]["actions"][1]["route"], "/projection")
        self.assertEqual(data["results_guide"]["about_cta"]["route"], "/about")
        self.assertEqual(data["final_cta"]["primary_cta"]["route"], "/today")
        self.assertEqual(data["final_cta"]["secondary_cta"]["route"], "/projection")

    def test_home_v3_endpoint_rejects_non_get_method_using_error_format(self):
        response = self.client.post(reverse("home-v3"), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertFalse(response.data["success"])
        self.assertEqual(
            response.data["error"]["status"],
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertIn("details", response.data["error"])


class AboutV3ApiTests(APISimpleTestCase):
    def test_about_v3_endpoint_returns_success_response(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

    def test_about_v3_endpoint_returns_exact_contract_data(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(response.data["data"], ABOUT_V3_CONTENT)

    def test_about_v3_endpoint_returns_all_top_level_sections(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(
            list(response.data["data"]),
            [
                "hero",
                "section_navigation",
                "purpose",
                "team",
                "project",
                "data",
                "results",
                "cta",
                "disclaimer",
            ],
        )

    def test_about_v3_navigation_and_hero_priority_panel_match_contract(self):
        response = self.client.get(reverse("about-v3"))
        data = response.data["data"]

        self.assertEqual(
            data["section_navigation"],
            [
                {"number": "01", "label": "Our purpose", "target": "purpose"},
                {"number": "02", "label": "Our team", "target": "team"},
                {"number": "03", "label": "Data & trust", "target": "data"},
                {
                    "number": "04",
                    "label": "Understanding results",
                    "target": "results",
                },
            ],
        )
        self.assertEqual(
            data["hero"]["priority_panel"]["factors"],
            [
                "Population",
                "Housing",
                "Environment",
                "Healthcare",
                "Education",
                "Green Space",
                "Transport",
            ],
        )

    def test_about_v3_team_members_match_contract(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(
            response.data["data"]["team"]["members"],
            [
                {
                    "id": "rui",
                    "name": "Rui Fu",
                    "discipline": "Artificial Intelligence",
                    "discipline_short": "AI",
                    "image": "/team/rui.png",
                },
                {
                    "id": "rahul_w",
                    "name": "Rahul W.",
                    "discipline": "Data Science",
                    "discipline_short": "DS",
                    "image": "/team/rahulW.png",
                },
                {
                    "id": "rahul_p",
                    "name": "Rahul P.",
                    "discipline": "Information Technology",
                    "discipline_short": "IT",
                    "image": "/team/rahulP.png",
                },
                {
                    "id": "rhea",
                    "name": "Rhea",
                    "discipline": "Information Technology",
                    "discipline_short": "IT",
                    "image": "/team/rhea.png",
                },
                {
                    "id": "eddie",
                    "name": "Eddie",
                    "discipline": "Business Information Systems",
                    "discipline_short": "BIS",
                    "image": "/team/eddie.png",
                },
            ],
        )

    def test_about_v3_sources_are_in_expected_order(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(
            [source["id"] for source in response.data["data"]["data"]["sources"]],
            [
                "population",
                "population_projection",
                "housing",
                "environment",
                "green_space",
                "education",
                "healthcare",
                "transport",
            ],
        )

    def test_about_v3_results_items_match_contract(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(
            [item["key"] for item in response.data["data"]["results"]["items"]],
            [
                "personalised",
                "no_data",
                "projection",
            ],
        )

    def test_about_v3_methodology_sections_match_contract(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(
            [
                section["key"]
                for section in response.data["data"]["data"]["methodology"][
                    "sections"
                ]
            ],
            [
                "geography",
                "personalised_results",
                "projections",
                "missing_data",
                "limitations",
            ],
        )

    def test_about_v3_methodology_path_matches_contract(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(
            response.data["data"]["data"]["methodology"]["full_methodology"][
                "path"
            ],
            "/methodology",
        )

    def test_about_v3_sdg_number_matches_contract(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(response.data["data"]["project"]["sdg"]["number"], 11)

    def test_about_v3_disclaimer_back_action_matches_contract(self):
        response = self.client.get(reverse("about-v3"))

        self.assertEqual(
            response.data["data"]["disclaimer"]["back_action"]["path"],
            "/",
        )

    def test_about_v3_endpoint_rejects_post_with_standard_error_envelope(self):
        response = self.client.post(reverse("about-v3"), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertFalse(response.data["success"])
        self.assertEqual(
            response.data["error"]["status"],
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )
        self.assertIn("details", response.data["error"])

    def test_about_v3_endpoint_returns_standard_500_error(self):
        with patch(
            "core.views.get_about_v3_content",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("about-v3"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertFalse(response.data["success"])
        self.assertEqual(
            response.data["error"],
            {
                "status": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "message": "Unable to load about page content.",
            },
        )


class LiveabilityApiTests(APISimpleTestCase):
    def patch_factor_score_lookup(self, rows=None):
        lookup_patcher = patch(
            "core.liveability_service.get_factor_score_lookup",
            return_value=build_mock_factor_score_lookup(rows),
        )
        lookup = lookup_patcher.start()
        self.addCleanup(lookup_patcher.stop)

        return lookup

    def test_areas_endpoint_returns_feature_collection(self):
        response = self.client.get(reverse("liveability-areas"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"]["type"], "FeatureCollection")

    def test_areas_endpoint_returns_all_csv_features(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]

        self.assertEqual(len(features), 361)
        self.assertEqual(len(features), len(get_area_records()))

    def test_areas_endpoint_first_feature_matches_csv_contract(self):
        response = self.client.get(reverse("liveability-areas"))
        feature = response.data["data"]["features"][0]
        properties = feature["properties"]

        self.assertEqual(feature["id"], "206011106")
        self.assertEqual(properties["sa2_code"], "206011106")
        self.assertEqual(properties["asgs_code"], "206011106")
        self.assertEqual(properties["name"], "Brunswick East")

    def test_areas_endpoint_flinders_feature_matches_csv_contract(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]
        feature = next(
            feature
            for feature in features
            if feature["properties"]["sa2_code"] == "214021378"
        )

        self.assertEqual(feature["properties"]["name"], "Flinders")
        self.assertEqual(feature["geometry"]["type"], "MultiPolygon")

    def test_areas_endpoint_returns_unique_sa2_codes(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]
        sa2_codes = [
            feature["properties"]["sa2_code"]
            for feature in features
        ]

        self.assertEqual(len(sa2_codes), 361)
        self.assertEqual(len(set(sa2_codes)), 361)
        self.assertTrue(all(sa2_codes))

    def test_areas_endpoint_keeps_asgs_code_as_sa2_alias(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]

        for feature in features:
            with self.subTest(feature_id=feature["id"]):
                properties = feature["properties"]
                self.assertEqual(properties["asgs_code"], properties["sa2_code"])

    def test_areas_endpoint_preserves_csv_metadata(self):
        response = self.client.get(reverse("liveability-areas"))
        features = response.data["data"]["features"]
        records = get_area_records()

        for feature, record in zip(features, records):
            with self.subTest(sa2_code=record["sa2_code"]):
                properties = feature["properties"]
                self.assertEqual(feature["id"], record["sa2_code"])
                self.assertEqual(properties["area_id"], record["area_id"])
                self.assertEqual(properties["asgs_code"], record["sa2_code"])
                self.assertEqual(properties["sa2_code"], record["sa2_code"])
                self.assertEqual(properties["name"], record["name"])
                self.assertEqual(properties["short_name"], record["short_name"])
                self.assertEqual(properties["region"], record["region"])

    def test_areas_endpoint_returns_numeric_csv_values_as_numbers(self):
        response = self.client.get(reverse("liveability-areas"))
        properties = response.data["data"]["features"][0]["properties"]

        for field_name in [
            "centroid_lat",
            "centroid_lon",
            "area_sqkm",
            "km_from_cbd",
        ]:
            with self.subTest(field_name=field_name):
                self.assertIsInstance(properties[field_name], float)

    def test_areas_endpoint_preserves_supplied_geojson_geometry(self):
        response = self.client.get(reverse("liveability-areas"))
        first_feature = response.data["data"]["features"][0]
        first_record = get_area_records()[0]

        self.assertEqual(first_feature["geometry"], first_record["geometry"])

    def test_areas_endpoint_accepts_polygon_and_multipolygon_geometries(self):
        response = self.client.get(reverse("liveability-areas"))
        geometry_types = {
            feature["geometry"]["type"]
            for feature in response.data["data"]["features"]
        }

        self.assertEqual(geometry_types, {"Polygon", "MultiPolygon"})

    def test_areas_endpoint_rejects_non_get_method(self):
        response = self.client.post(reverse("liveability-areas"), {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertFalse(response.data["success"])
        self.assertEqual(
            response.data["error"]["status"],
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_config_endpoint_success(self):
        response = self.client.get(reverse("liveability-config"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        data = response.data["data"]
        self.assertEqual(data["current_year"], 2026)
        self.assertEqual(
            data["supported_years"],
            [2026, 2027, 2032, 2037, 2042, 2047, 2052],
        )
        self.assertTrue(data["is_mock"])
        self.assertEqual(data["mock_notice"], MOCK_NOTICE)
        self.assertEqual(
            [factor["key"] for factor in data["factors"]],
            ["population", "housing", "climate"],
        )

        for factor in data["factors"]:
            self.assertEqual(factor["weight"]["min"], 1)
            self.assertEqual(factor["weight"]["max"], 5)
            self.assertEqual(factor["weight"]["default"], 3)

    def test_calculation_success_with_default_weights(self):
        lookup = self.patch_factor_score_lookup()

        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])

        data = response.data["data"]
        self.assertFalse(data["is_mock"])
        self.assertEqual(
            [year_result["year"] for year_result in data["years"]],
            CALCULATION_YEARS,
        )
        self.assertEqual(len(data["years"]), 27)

        first_year = data["years"][0]
        self.assertEqual(first_year["year"], 2026)
        self.assertEqual(len(first_year["areas"]), 361)

        area = first_year["areas"][0]
        self.assertEqual(area["area_id"], 1)
        self.assertEqual(area["sa2_code"], "206011106")
        self.assertEqual(area["asgs_code"], area["sa2_code"])
        self.assertEqual(area["name"], "Brunswick East")
        self.assertEqual(area["factor_scores"], {
            "population": 48.0,
            "housing": 64.24,
            "climate": 81.06,
        })
        lookup.assert_called_once()

    def test_calculation_success_with_different_valid_weights(self):
        self.patch_factor_score_lookup()

        weights = {
            "population": 3,
            "housing": 4,
            "climate": 2,
        }

        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": weights,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]["years"]), len(CALCULATION_YEARS))
        self.assertEqual(len(response.data["data"]["years"][0]["areas"]), 361)

    def test_calculation_weights_do_not_change_database_factor_scores(self):
        self.patch_factor_score_lookup()

        first_response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": {
                    "population": 1,
                    "housing": 1,
                    "climate": 1,
                },
            },
            format="json",
        )
        second_response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": {
                    "population": 5,
                    "housing": 1,
                    "climate": 1,
                },
            },
            format="json",
        )

        first_area = first_response.data["data"]["years"][0]["areas"][0]
        second_area = second_response.data["data"]["years"][0]["areas"][0]
        self.assertEqual(first_area["factor_scores"], second_area["factor_scores"])

    def test_calculation_returns_sa2_code(self):
        self.patch_factor_score_lookup()

        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        area = response.data["data"]["years"][0]["areas"][0]
        self.assertIn("sa2_code", area)
        self.assertEqual(area["sa2_code"], get_area_records()[0]["sa2_code"])
        self.assertEqual(area["asgs_code"], area["sa2_code"])

    def test_calculation_returns_areas_for_every_calculation_year(self):
        self.patch_factor_score_lookup()

        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        year_results = response.data["data"]["years"]

        self.assertEqual(len(year_results), 27)
        self.assertEqual(
            [year_result["year"] for year_result in year_results],
            list(range(2026, 2053)),
        )

        for year_result in year_results:
            with self.subTest(year=year_result["year"]):
                self.assertIn(year_result["year"], CALCULATION_YEARS)
                self.assertEqual(len(year_result["areas"]), 361)

    def test_calculation_maps_database_scores_by_sa2_code_and_year(self):
        self.patch_factor_score_lookup()

        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )
        first_year = response.data["data"]["years"][0]
        first_area = first_year["areas"][0]

        self.assertEqual(first_year["year"], 2026)
        self.assertEqual(first_area["sa2_code"], "206011106")
        self.assertEqual(first_area["factor_scores"], {
            "population": 48.0,
            "housing": 64.24,
            "climate": 81.06,
        })

    def test_calculation_returns_null_for_missing_factor_scores(self):
        rows = build_mock_factor_score_rows()
        rows[0] = (
            "206011106",
            2026,
            None,
            None,
            Decimal("81.06"),
        )
        self.patch_factor_score_lookup(rows)

        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        first_area = response.data["data"]["years"][0]["areas"][0]
        self.assertEqual(first_area["sa2_code"], "206011106")
        self.assertEqual(first_area["factor_scores"], {
            "population": None,
            "housing": None,
            "climate": 81.06,
        })

    def test_areas_and_calculation_return_same_sa2_codes(self):
        self.patch_factor_score_lookup()

        areas_response = self.client.get(reverse("liveability-areas"))
        calculation_response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": VALID_WEIGHTS,
            },
            format="json",
        )

        area_sa2_codes = {
            feature["properties"]["sa2_code"]
            for feature in areas_response.data["data"]["features"]
        }

        for year_result in calculation_response.data["data"]["years"]:
            with self.subTest(year=year_result["year"]):
                calculation_sa2_codes = {
                    area["sa2_code"]
                    for area in year_result["areas"]
                }

                self.assertEqual(area_sa2_codes, calculation_sa2_codes)

    def test_missing_weights(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {},
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("weights", response.data["error"]["details"])

    def test_missing_one_required_factor(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": {
                    "population": 3,
                    "housing": 4,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("climate", response.data["error"]["details"]["weights"])

    def test_extra_factor(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": {
                    "population": 3,
                    "housing": 4,
                    "climate": 2,
                    "transport": 5,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("transport", response.data["error"]["details"]["weights"])

    def test_weight_below_one(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": {
                    "population": 0,
                    "housing": 4,
                    "climate": 2,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("population", response.data["error"]["details"]["weights"])

    def test_weight_above_five(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": {
                    "population": 3,
                    "housing": 6,
                    "climate": 2,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("housing", response.data["error"]["details"]["weights"])

    def test_non_integer_weight(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": {
                    "population": 3,
                    "housing": "4",
                    "climate": 2,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("housing", response.data["error"]["details"]["weights"])

    def test_boolean_weight(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            {
                "weights": {
                    "population": True,
                    "housing": 4,
                    "climate": 2,
                },
            },
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("population", response.data["error"]["details"]["weights"])

    def test_malformed_request_shape(self):
        response = self.client.post(
            reverse("liveability-calculate"),
            [VALID_WEIGHTS],
            format="json",
        )

        self.assert_validation_error(response)
        self.assertIn("non_field_errors", response.data["error"]["details"])

    def assert_validation_error(self, response):
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["error"]["status"], status.HTTP_400_BAD_REQUEST)


class LiveabilityV2ApiTests(APISimpleTestCase):
    def patch_v2_score_service(self, years=None):
        service_patcher = patch(
            "core.views.get_liveability_v2_scores",
            return_value=years or build_mock_v2_year_results(),
        )
        service = service_patcher.start()
        self.addCleanup(service_patcher.stop)

        return service

    def test_v2_config_endpoint_success(self):
        response = self.client.get(reverse("liveability-v2-config"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"], LIVEABILITY_V2_CONFIG)

    def test_v2_config_year_order_and_projection_years_match_contract(self):
        response = self.client.get(reverse("liveability-v2-config"))
        data = response.data["data"]

        self.assertEqual(
            data["supported_years"],
            [2026, 2027, 2032, 2037, 2042, 2047, 2052],
        )
        self.assertEqual(data["projection_years"], [2027, 2032, 2037, 2042, 2047, 2052])

    def test_v2_config_factor_order_and_fields_match_contract(self):
        response = self.client.get(reverse("liveability-v2-config"))
        factors = response.data["data"]["factors"]

        self.assertEqual(
            [factor["key"] for factor in factors],
            list(LIVEABILITY_V2_FACTOR_KEYS),
        )

        for factor in factors:
            with self.subTest(factor=factor["key"]):
                self.assertEqual(
                    list(factor),
                    [
                        "key",
                        "label",
                        "description",
                        "default_selected",
                        "priority",
                    ],
                )
                self.assertEqual(factor["priority"], {
                    "min": 1,
                    "max": 5,
                    "default": 3,
                })

    def test_v2_areas_endpoint_success_and_matches_v1_areas(self):
        v1_response = self.client.get(reverse("liveability-areas"))
        v2_response = self.client.get(reverse("liveability-v2-areas"))

        self.assertEqual(v2_response.status_code, status.HTTP_200_OK)
        self.assertTrue(v2_response.data["success"])
        self.assertEqual(v2_response.data["data"], v1_response.data["data"])

    def test_v2_scores_endpoint_success(self):
        self.patch_v2_score_service()

        response = self.client.get(reverse("liveability-v2-scores"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(
            [year_result["year"] for year_result in response.data["data"]["years"]],
            [2026, 2027, 2032, 2037, 2042, 2047, 2052],
        )

    def test_v2_scores_data_type_current_then_projection(self):
        self.patch_v2_score_service()

        response = self.client.get(reverse("liveability-v2-scores"))
        years = response.data["data"]["years"]

        self.assertEqual(years[0]["year"], 2026)
        self.assertEqual(years[0]["data_type"], "current")

        for year_result in years[1:]:
            with self.subTest(year=year_result["year"]):
                self.assertEqual(year_result["data_type"], "projection")

    def test_v2_scores_area_contract_has_only_required_fields(self):
        self.patch_v2_score_service()

        response = self.client.get(reverse("liveability-v2-scores"))
        area = response.data["data"]["years"][0]["areas"][0]

        self.assertEqual(list(area), ["sa2_code", "name", "factor_scores"])
        self.assertNotIn("weights", area)
        self.assertNotIn("liveability_score", area)
        self.assertNotIn("overall_score", area)

    def test_v2_scores_include_all_six_factor_keys_in_order(self):
        self.patch_v2_score_service()

        response = self.client.get(reverse("liveability-v2-scores"))
        area = response.data["data"]["years"][0]["areas"][0]

        self.assertEqual(
            list(area["factor_scores"]),
            list(LIVEABILITY_V2_FACTOR_KEYS),
        )
        self.assertEqual(area["factor_scores"], {
            "population": 48.0,
            "housing": 64.24,
            "climate": 81.06,
            "healthcare": 76.5,
            "schools": 71.2,
            "green_space": 83.4,
        })

    def test_v2_scores_missing_factor_and_missing_area_year_return_nulls(self):
        years = build_mock_v2_year_results()
        years[0]["areas"].append({
            "sa2_code": "206011107",
            "name": "Brunswick West",
            "factor_scores": {
                "population": None,
                "housing": None,
                "climate": None,
                "healthcare": None,
                "schools": None,
                "green_space": None,
            },
        })
        years[0]["areas"][0]["factor_scores"] = {
            "population": 48.0,
            "housing": None,
            "climate": None,
            "healthcare": None,
            "schools": None,
            "green_space": None,
        }
        years[1]["areas"][0]["factor_scores"] = {
            "population": None,
            "housing": None,
            "climate": None,
            "healthcare": None,
            "schools": None,
            "green_space": None,
        }
        self.patch_v2_score_service(years)

        response = self.client.get(reverse("liveability-v2-scores"))
        first_area = response.data["data"]["years"][0]["areas"][0]
        second_area = response.data["data"]["years"][0]["areas"][1]
        first_area_2027 = response.data["data"]["years"][1]["areas"][0]

        self.assertEqual(first_area["factor_scores"], {
            "population": 48.0,
            "housing": None,
            "climate": None,
            "healthcare": None,
            "schools": None,
            "green_space": None,
        })
        self.assertEqual(second_area["factor_scores"], {
            "population": None,
            "housing": None,
            "climate": None,
            "healthcare": None,
            "schools": None,
            "green_space": None,
        })
        self.assertEqual(first_area_2027["factor_scores"], {
            "population": None,
            "housing": None,
            "climate": None,
            "healthcare": None,
            "schools": None,
            "green_space": None,
        })

    def test_v2_scores_response_has_no_weight_or_overall_fields(self):
        self.patch_v2_score_service()

        response = self.client.get(reverse("liveability-v2-scores"))
        data = response.data["data"]

        self.assertNotIn("weights", data)
        self.assertNotIn("liveability_score", data)
        self.assertNotIn("overall_score", data)

    def test_v2_info_endpoint_success_and_returns_static_contract_content(self):
        response = self.client.get(reverse("liveability-v2-info"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"], LIVEABILITY_V2_INFO)

    def test_v2_endpoints_reject_post_with_standard_error_envelope(self):
        endpoint_names = [
            "liveability-v2-config",
            "liveability-v2-areas",
            "liveability-v2-scores",
            "liveability-v2-info",
        ]

        for endpoint_name in endpoint_names:
            with self.subTest(endpoint=endpoint_name):
                response = self.client.post(reverse(endpoint_name), {}, format="json")

                self.assertEqual(
                    response.status_code,
                    status.HTTP_405_METHOD_NOT_ALLOWED,
                )
                self.assertFalse(response.data["success"])
                self.assertEqual(
                    response.data["error"]["status"],
                    status.HTTP_405_METHOD_NOT_ALLOWED,
                )
                self.assertIn("details", response.data["error"])

    def test_v2_config_endpoint_returns_required_500_message(self):
        with patch(
            "core.views.get_liveability_v2_config",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("liveability-v2-config"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Unable to load liveability configuration.",
        )

    def test_v2_areas_endpoint_returns_required_500_message(self):
        with patch(
            "core.views.get_area_feature_collection",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("liveability-v2-areas"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Unable to load Greater Melbourne area data.",
        )

    def test_v2_scores_endpoint_returns_required_500_message(self):
        with patch(
            "core.views.get_liveability_v2_scores",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("liveability-v2-scores"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Unable to load liveability score data.",
        )

    def test_v2_info_endpoint_returns_required_500_message(self):
        with patch(
            "core.views.get_liveability_v2_info",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("liveability-v2-info"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Unable to load liveability information.",
        )

    def test_v2_info_endpoint_returns_invalid_config_500_message(self):
        with patch(
            "core.views.get_liveability_v2_info",
            side_effect=LiveabilityV2ContentError("invalid"),
        ):
            response = self.client.get(reverse("liveability-v2-info"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Liveability information configuration is invalid.",
        )


class LiveabilityV3ApiTests(APISimpleTestCase):
    def setUp(self):
        super().setUp()
        config_patcher = patch(
            "core.views.get_liveability_v3_config",
            return_value=build_mock_v3_config(),
        )
        config_patcher.start()
        self.addCleanup(config_patcher.stop)

    def patch_v3_position_service(self, years=None):
        service_patcher = patch(
            "core.views.get_liveability_v3_positions",
            return_value=years or build_mock_v3_year_results(),
        )
        service = service_patcher.start()
        self.addCleanup(service_patcher.stop)

        return service

    def test_v3_config_endpoint_success(self):
        response = self.client.get(reverse("liveability-v3-config"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"], build_mock_v3_config())

    def test_v3_config_year_order_and_projection_years_match_contract(self):
        response = self.client.get(reverse("liveability-v3-config"))
        data = response.data["data"]

        self.assertEqual(
            data["supported_years"],
            [2026, 2027, 2032, 2037, 2042, 2047, 2052],
        )
        self.assertEqual(data["projection_years"], [2027, 2032, 2037, 2042, 2047, 2052])

    def test_v3_config_factor_order_and_metadata_match_contract(self):
        response = self.client.get(reverse("liveability-v3-config"))
        factors = response.data["data"]["factors"]

        self.assertEqual(
            [factor["key"] for factor in factors],
            [
                "population",
                "housing",
                "environment",
                "green_space",
                "education",
                "healthcare",
                "transport",
            ],
        )
        self.assertNotIn("climate", LIVEABILITY_V3_FACTOR_KEYS)
        self.assertNotIn("schools", LIVEABILITY_V3_FACTOR_KEYS)

        for factor in factors:
            with self.subTest(factor=factor["key"]):
                self.assertTrue(factor["default_selected"])
                self.assertEqual(factor["importance"], {
                    "min": 1,
                    "max": 5,
                    "step": 1,
                    "default": 3,
                })

        self.assertEqual(
            [factor["order"] for factor in factors],
            list(range(1, 8)),
        )

    def test_v3_config_population_and_housing_preferences_match_contract(self):
        factors = {
            factor["key"]: factor
            for factor in self.client.get(
                reverse("liveability-v3-config")
            ).data["data"]["factors"]
        }

        self.assertEqual(
            factors["population"]["options"],
            [
                {
                    "key": "low",
                    "label": "Low",
                    "order": 1,
                    "target_position": 0,
                    "user_value": None,
                },
                {
                    "key": "medium",
                    "label": "Medium",
                    "order": 2,
                    "target_position": 50,
                    "user_value": None,
                },
                {
                    "key": "high",
                    "label": "High",
                    "order": 3,
                    "target_position": 100,
                    "user_value": None,
                },
            ],
        )
        self.assertEqual(factors["housing"]["match_type"], "at_most")
        self.assertEqual(factors["housing"]["user_input"]["type"], "currency")

        for factor_key in (
            "environment",
            "green_space",
            "education",
            "healthcare",
            "transport",
        ):
            with self.subTest(factor=factor_key):
                self.assertEqual(factors[factor_key]["options"], [
                    {
                        "key": (
                            "near"
                            if factor_key in {"environment", "healthcare"}
                            else "high"
                        ),
                        "label": (
                            "Near"
                            if factor_key in {"environment", "healthcare"}
                            else "High"
                        ),
                        "order": 1,
                        "target_position": 75.5,
                        "user_value": None,
                    },
                ])

    def test_v3_config_filters_bands_and_recommendation_match_contract(self):
        data = self.client.get(reverse("liveability-v3-config")).data["data"]

        self.assertEqual(
            data["importance_labels"],
            {
                "1": "Very low",
                "2": "Low",
                "3": "Moderate",
                "4": "High",
                "5": "Very high",
            },
        )
        self.assertEqual(
            data["filters"],
            [
                {
                    "key": "max_weekly_rent",
                    "label": "Maximum weekly rent",
                    "operator": "lte",
                    "source": {
                        "type": "factor",
                        "factor": "housing",
                        "field": "value",
                    },
                    "input_type": "currency",
                    "unit": "AUD/week",
                    "step": 10,
                    "default_active": False,
                    "missing_behavior": "exclude",
                },
                {
                    "key": "max_hospital_distance",
                    "label": "Hospital access",
                    "operator": "lte",
                    "source": {
                        "type": "factor",
                        "factor": "healthcare",
                        "field": "value",
                    },
                    "input_type": "number",
                    "unit": "km",
                    "step": 1,
                    "default_active": False,
                    "missing_behavior": "exclude",
                },
                {
                    "key": "max_beach_distance",
                    "label": "Beach access",
                    "operator": "lte",
                    "source": {
                        "type": "factor",
                        "factor": "environment",
                        "field": "value",
                    },
                    "input_type": "number",
                    "unit": "km",
                    "step": 1,
                    "default_active": False,
                    "missing_behavior": "exclude",
                },
                {
                    "key": "max_cbd_distance",
                    "label": "Distance from Melbourne CBD",
                    "operator": "lte",
                    "source": {"type": "area", "field": "km_from_cbd"},
                    "input_type": "number",
                    "unit": "km",
                    "step": 1,
                    "default_active": False,
                    "missing_behavior": "exclude",
                },
            ],
        )
        self.assertEqual(
            data["result_bands"],
            [
                {"key": "low", "label": "Low", "min": 0, "max": 45},
                {"key": "medium", "label": "Medium", "min": 46, "max": 75},
                {"key": "high", "label": "High", "min": 76, "max": 100},
            ],
        )
        self.assertEqual(
            data["recommendation"],
            {
                "label": "Recommended",
                "top_n": 5,
                "primary_sort": {
                    "field": "personalised_liveability",
                    "direction": "desc",
                },
                "tie_breaker": {
                    "field": "km_from_cbd",
                    "direction": "asc",
                },
            },
        )

    def test_v3_areas_endpoint_success_and_matches_v1_areas(self):
        v1_response = self.client.get(reverse("liveability-areas"))
        v3_response = self.client.get(reverse("liveability-v3-areas"))

        self.assertEqual(v3_response.status_code, status.HTTP_200_OK)
        self.assertTrue(v3_response.data["success"])
        self.assertEqual(v3_response.data["data"], v1_response.data["data"])

        feature = v3_response.data["data"]["features"][0]
        self.assertIn("sa2_code", feature["properties"])
        self.assertIn("km_from_cbd", feature["properties"])

    def test_v3_positions_endpoint_success_and_all_supported_years(self):
        self.patch_v3_position_service()

        response = self.client.get(reverse("liveability-v3-positions"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(
            [year_result["year"] for year_result in response.data["data"]["years"]],
            [2026, 2027, 2032, 2037, 2042, 2047, 2052],
        )

    def test_v3_positions_data_type_current_then_projection(self):
        self.patch_v3_position_service()

        response = self.client.get(reverse("liveability-v3-positions"))
        years = response.data["data"]["years"]

        self.assertEqual(years[0]["year"], 2026)
        self.assertEqual(years[0]["data_type"], "current")

        for year_result in years[1:]:
            with self.subTest(year=year_result["year"]):
                self.assertEqual(year_result["data_type"], "projection")

    def test_v3_positions_area_and_factor_contract(self):
        self.patch_v3_position_service()

        response = self.client.get(reverse("liveability-v3-positions"))
        area = response.data["data"]["years"][0]["areas"][0]

        self.assertEqual(
            list(area),
            [
                "sa2_code",
                "name",
                "factors_available",
                "any_estimated",
                "any_extrapolated",
                "factors",
            ],
        )
        self.assertEqual(
            list(area["factors"]),
            list(LIVEABILITY_V3_FACTOR_KEYS),
        )
        self.assertEqual(
            list(area["factors"]["population"]),
            [
                "position",
                "value",
                "availability",
                "quality_flag",
                "is_extrapolated",
            ],
        )
        self.assertNotIn("liveability_score", area)
        self.assertNotIn("personalised_liveability", area)
        self.assertNotIn("overall_score", area)
        self.assertNotIn("weights", area)
        self.assertNotIn("rank", area)

    def test_v3_info_endpoint_success_and_returns_static_contract_content(self):
        response = self.client.get(reverse("liveability-v3-info"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["success"])
        self.assertEqual(response.data["data"], EXPECTED_LIVEABILITY_V3_INFO)

    def test_v3_info_contract_keys_and_ordered_collections(self):
        data = self.client.get(reverse("liveability-v3-info")).data["data"]

        self.assertEqual(
            list(data),
            [
                "title",
                "subtitle",
                "getting_started",
                "map_guide",
                "match_explainer",
                "future_projection",
                "factors",
            ],
        )
        self.assertEqual(
            [step["key"] for step in data["getting_started"]["steps"]],
            ["choose_factors", "set_preferences", "explore_results"],
        )
        self.assertEqual(
            [state["key"] for state in data["map_guide"]["states"]],
            ["excluded", "no_data", "recommended"],
        )
        self.assertEqual(len(data["match_explainer"]["details"]), 3)
        self.assertEqual(
            [factor["key"] for factor in data["factors"]],
            list(LIVEABILITY_V3_FACTOR_KEYS),
        )

    def test_v3_endpoints_reject_post_with_standard_error_envelope(self):
        endpoint_names = [
            "liveability-v3-config",
            "liveability-v3-areas",
            "liveability-v3-positions",
            "liveability-v3-info",
        ]

        for endpoint_name in endpoint_names:
            with self.subTest(endpoint=endpoint_name):
                response = self.client.post(reverse(endpoint_name), {}, format="json")

                self.assertEqual(
                    response.status_code,
                    status.HTTP_405_METHOD_NOT_ALLOWED,
                )
                self.assertFalse(response.data["success"])
                self.assertEqual(
                    response.data["error"]["status"],
                    status.HTTP_405_METHOD_NOT_ALLOWED,
                )
                self.assertIn("details", response.data["error"])

    def test_v3_config_endpoint_returns_required_500_message(self):
        with patch(
            "core.views.get_liveability_v3_config",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("liveability-v3-config"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Unable to load liveability configuration.",
        )

    def test_v3_areas_endpoint_returns_required_500_message(self):
        with patch(
            "core.views.get_area_feature_collection",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("liveability-v3-areas"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Unable to load Greater Melbourne area data.",
        )

    def test_v3_positions_endpoint_returns_required_500_message(self):
        with patch(
            "core.views.get_liveability_v3_positions",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("liveability-v3-positions"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Unable to load liveability position data.",
        )

    def test_v3_info_endpoint_returns_required_500_message(self):
        with patch(
            "core.views.get_liveability_v3_info",
            side_effect=RuntimeError("boom"),
        ):
            response = self.client.get(reverse("liveability-v3-info"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Unable to load liveability information.",
        )

    def test_v3_info_endpoint_returns_invalid_config_500_message(self):
        with patch(
            "core.views.get_liveability_v3_info",
            side_effect=LiveabilityV3ContentError("invalid"),
        ):
            response = self.client.get(reverse("liveability-v3-info"))

        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertEqual(
            response.data["error"]["message"],
            "Liveability information configuration is invalid.",
        )


class LiveabilityServiceTests(TestCase):
    def patch_factor_score_cursor(self, rows=None):
        cursor_patcher = patch("core.liveability_service.connection.cursor")
        cursor_factory = cursor_patcher.start()
        self.addCleanup(cursor_patcher.stop)

        cursor = cursor_factory.return_value.__enter__.return_value
        cursor.fetchall.return_value = rows or build_mock_factor_score_rows()

        return cursor

    def test_dummy_weighted_average_function(self):
        score = calculate_weighted_average(
            {
                "population": 10,
                "housing": 20,
                "climate": 30,
            },
            {
                "population": 1,
                "housing": 1,
                "climate": 2,
            },
        )

        self.assertEqual(score, 22.5)

    def test_database_scores_do_not_change_for_valid_weight_combinations(self):
        cursor = self.patch_factor_score_cursor()

        weight_combinations = [
            {"population": 1, "housing": 1, "climate": 1},
            {"population": 5, "housing": 1, "climate": 1},
            {"population": 1, "housing": 5, "climate": 1},
            {"population": 1, "housing": 1, "climate": 5},
            {"population": 3, "housing": 4, "climate": 2},
            {"population": 5, "housing": 5, "climate": 5},
        ]

        for weights in weight_combinations:
            with self.subTest(weights=weights):
                years = calculate_liveability_for_supported_years(weights)

                for year_result in years:
                    self.assertIn(year_result["year"], CALCULATION_YEARS)

                    for area in year_result["areas"]:
                        self.assertEqual(area["factor_scores"], {
                            "population": 48.0,
                            "housing": 64.24,
                            "climate": 81.06,
                        })

        self.assertEqual(cursor.execute.call_count, len(weight_combinations))

    def test_factor_score_lookup_executes_one_database_query(self):
        cursor = self.patch_factor_score_cursor()

        lookup = get_factor_score_lookup()

        cursor.execute.assert_called_once()
        _, query_params = cursor.execute.call_args.args
        self.assertEqual(query_params, CALCULATION_YEARS)
        self.assertEqual(lookup[("206011106", 2026)], {
            "population": 48.0,
            "housing": 64.24,
            "climate": 81.06,
        })

    def test_factor_score_lookup_preserves_null_factor_scores(self):
        cursor = self.patch_factor_score_cursor([
            (
                "206011106",
                2026,
                None,
                None,
                Decimal("81.06"),
            ),
        ])

        lookup = get_factor_score_lookup()

        cursor.execute.assert_called_once()
        self.assertEqual(lookup[("206011106", 2026)], {
            "population": None,
            "housing": None,
            "climate": 81.06,
        })

    def test_missing_database_scores_raise_clear_error(self):
        rows = [
            row
            for row in build_mock_factor_score_rows()
            if not (row[0] == "206011106" and row[1] == 2026)
        ]
        self.patch_factor_score_cursor(rows)

        with self.assertRaisesRegex(
            MissingFactorScoreError,
            "Missing factor scores for SA2 206011106 in 2026.",
        ):
            calculate_liveability_for_supported_years(VALID_WEIGHTS)


class LiveabilityV2ServiceTests(TestCase):
    def patch_v2_factor_score_cursor(self, rows=None):
        cursor_patcher = patch("core.liveability_v2_service.connection.cursor")
        cursor_factory = cursor_patcher.start()
        self.addCleanup(cursor_patcher.stop)

        cursor = cursor_factory.return_value.__enter__.return_value
        cursor.fetchall.return_value = (
            build_mock_v2_factor_score_rows()
            if rows is None
            else rows
        )

        return cursor

    def test_v2_factor_score_lookup_executes_parameterised_query(self):
        cursor = self.patch_v2_factor_score_cursor()

        lookup = get_liveability_v2_factor_score_lookup()

        cursor.execute.assert_called_once()
        query, query_params = cursor.execute.call_args.args
        self.assertIn("f.code IN (%s, %s, %s, %s, %s, %s)", query)
        self.assertIn("sfs.year IN (%s, %s, %s, %s, %s, %s, %s)", query)
        self.assertIn("MAX(sfs.score) AS score", query)
        self.assertEqual(
            query_params,
            [
                "population",
                "housing",
                "climate",
                "healthcare",
                "schools",
                "green_space",
                2026,
                2027,
                2032,
                2037,
                2042,
                2047,
                2052,
            ],
        )
        self.assertEqual(lookup[("206011106", 2026)], {
            "population": 48.0,
            "housing": 64.24,
            "climate": 81.06,
            "healthcare": 76.5,
            "schools": 71.2,
            "green_space": 83.4,
        })

    def test_v2_scores_overlay_existing_rows_without_requiring_all_factors(self):
        self.patch_v2_factor_score_cursor([
            ("206011106", 2026, "population", Decimal("48.0")),
            ("206011106", 2026, "housing", Decimal("64.24")),
            ("206011106", 2026, "climate", Decimal("81.06")),
        ])

        years = get_liveability_v2_scores()
        first_area = years[0]["areas"][0]

        self.assertEqual(first_area["factor_scores"], {
            "population": 48.0,
            "housing": 64.24,
            "climate": 81.06,
            "healthcare": None,
            "schools": None,
            "green_space": None,
        })

    def test_v2_scores_keep_area_when_area_year_has_no_rows(self):
        self.patch_v2_factor_score_cursor([])

        years = get_liveability_v2_scores()

        self.assertEqual(len(years), 7)
        self.assertEqual(len(years[0]["areas"]), len(get_area_records()))
        self.assertEqual(years[0]["areas"][0]["factor_scores"], {
            "population": None,
            "housing": None,
            "climate": None,
            "healthcare": None,
            "schools": None,
            "green_space": None,
        })


class LiveabilityV3ServiceTests(TestCase):
    def patch_v3_cursor(self, rows):
        cursor_patcher = patch("core.liveability_v3_service.connection.cursor")
        cursor_factory = cursor_patcher.start()
        self.addCleanup(cursor_patcher.stop)

        cursor = cursor_factory.return_value.__enter__.return_value
        cursor.fetchall.return_value = rows
        return cursor

    def test_preference_options_query_and_mapping_use_confirmed_view(self):
        cursor = self.patch_v3_cursor(build_mock_v3_preference_rows())

        options = get_liveability_v3_preference_options()

        cursor.execute.assert_called_once()
        query, query_params = cursor.execute.call_args.args
        self.assertIn("FROM v_preference_config", query)
        self.assertIn("factor_code IN (%s, %s, %s, %s, %s)", query)
        self.assertEqual(
            query_params,
            [
                "environment",
                "green_space",
                "education",
                "healthcare",
                "transport",
            ],
        )
        self.assertEqual(options["environment"], [
            {
                "key": "near",
                "label": "Near",
                "order": 1,
                "target_position": 75.5,
                "user_value": None,
            },
        ])

    def test_database_config_preserves_contract_factor_order(self):
        self.patch_v3_cursor(build_mock_v3_preference_rows())

        config = get_liveability_v3_database_config()

        self.assertEqual(
            [factor["key"] for factor in config["factors"]],
            list(LIVEABILITY_V3_FACTOR_KEYS),
        )

    def test_position_query_uses_confirmed_view_and_supported_years(self):
        cursor = self.patch_v3_cursor(build_mock_v3_position_db_rows())

        rows = get_liveability_v3_position_rows()

        cursor.execute.assert_called_once()
        query, query_params = cursor.execute.call_args.args
        self.assertIn("FROM v_position_detail", query)
        self.assertIn("factor_code IN (%s, %s, %s, %s, %s, %s, %s)", query)
        self.assertIn("year IN (%s, %s, %s, %s, %s, %s, %s)", query)
        self.assertEqual(
            query_params,
            [
                *LIVEABILITY_V3_FACTOR_KEYS,
                2026,
                2027,
                2032,
                2037,
                2042,
                2047,
                2052,
            ],
        )
        self.assertNotIn(2028, query_params)
        self.assertEqual(len(rows), 7)

    def test_position_lookup_preserves_valid_zero(self):
        row = build_mock_v3_position_rows()[0]

        factor = build_liveability_v3_position_lookup([row])[
            ("206011106", 2026)
        ]["population"]

        self.assertEqual(factor, {
            "position": 0.0,
            "value": 0.0,
            "availability": "available",
            "quality_flag": "ok",
            "is_extrapolated": False,
        })

    def test_position_lookup_normalises_missing_values(self):
        row = build_mock_v3_position_rows()[0]
        row.update({
            "position": None,
            "value": 42,
            "availability": "insufficient_data",
            "quality_flag": "estimated",
            "is_extrapolated": True,
        })

        factor = build_liveability_v3_position_lookup([row])[
            ("206011106", 2026)
        ]["population"]

        self.assertEqual(factor, {
            "position": None,
            "value": None,
            "availability": "insufficient_data",
            "quality_flag": None,
            "is_extrapolated": True,
        })

    def test_position_lookup_returns_positive_distances(self):
        rows = [
            row
            for row in build_mock_v3_position_rows()
            if row["factor_key"] in {"environment", "healthcare"}
        ]

        factors = build_liveability_v3_position_lookup(rows)[
            ("206011106", 2026)
        ]

        self.assertEqual(factors["environment"]["value"], 8.2)
        self.assertEqual(factors["healthcare"]["value"], 2.6)
        self.assertEqual(factors["environment"]["position"], 50.0)
        self.assertEqual(factors["healthcare"]["position"], 50.0)

    def test_positions_calculate_area_summary_metadata(self):
        years = build_mock_v3_year_results()
        area = years[0]["areas"][0]

        self.assertEqual(area["factors_available"], 7)
        self.assertTrue(area["any_estimated"])
        self.assertTrue(area["any_extrapolated"])
        self.assertEqual(
            area["factors"]["housing"]["quality_flag"],
            "estimated",
        )
        self.assertTrue(area["factors"]["transport"]["is_extrapolated"])

    def test_decimal_position_values_become_json_safe_numbers(self):
        row = build_mock_v3_position_rows()[0]
        row.update({
            "position": Decimal("12.25"),
            "value": Decimal("345.67"),
        })

        factor = build_liveability_v3_position_lookup([row])[
            ("206011106", 2026)
        ]["population"]

        self.assertEqual(factor["position"], 12.25)
        self.assertEqual(factor["value"], 345.67)
        self.assertIsInstance(factor["position"], float)
        self.assertIsInstance(factor["value"], float)

    def test_positions_fill_missing_factor_and_area_year_data(self):
        years = build_liveability_v3_positions(
            build_mock_v3_position_rows()[:1],
            area_records=[
                {"sa2_code": "206011106", "name": "Brunswick East"},
            ],
        )

        current_area = years[0]["areas"][0]
        future_area = years[1]["areas"][0]

        self.assertEqual(current_area["factors_available"], 1)
        self.assertEqual(
            current_area["factors"]["housing"]["availability"],
            "insufficient_data",
        )
        self.assertEqual(future_area["factors_available"], 0)
        self.assertTrue(
            all(
                factor["position"] is None and factor["value"] is None
                for factor in future_area["factors"].values()
            )
        )

    def test_missing_education_and_green_space_follow_database_availability(self):
        rows = build_mock_v3_position_rows()
        for row in rows:
            if row["factor_key"] in {"education", "green_space"}:
                row.update({
                    "position": None,
                    "value": None,
                    "availability": "insufficient_data",
                    "quality_flag": None,
                    "is_extrapolated": row["factor_key"] == "education",
                })

        years = build_liveability_v3_positions(
            rows,
            area_records=[
                {"sa2_code": "206011106", "name": "Brunswick East"},
            ],
        )
        area = years[0]["areas"][0]

        self.assertEqual(area["factors_available"], 5)
        for factor_key in ("education", "green_space"):
            with self.subTest(factor=factor_key):
                self.assertEqual(area["factors"][factor_key], {
                    "position": None,
                    "value": None,
                    "availability": "insufficient_data",
                    "quality_flag": None,
                    "is_extrapolated": factor_key == "education",
                })
        self.assertTrue(area["any_extrapolated"])

    def test_duplicate_position_rows_are_rejected(self):
        row = build_mock_v3_position_rows()[0]

        with self.assertRaises(LiveabilityV3DataSourceError):
            build_liveability_v3_position_lookup([row, row.copy()])

    def test_intermediate_database_years_are_not_returned(self):
        intermediate_row = build_mock_v3_position_rows()[0]
        intermediate_row["year"] = 2028

        years = build_liveability_v3_positions(
            [intermediate_row],
            area_records=[
                {"sa2_code": "206011106", "name": "Brunswick East"},
            ],
        )

        self.assertEqual(
            [year_result["year"] for year_result in years],
            list(SUPPORTED_YEARS),
        )
        self.assertTrue(
            all(
                year_result["areas"][0]["factors_available"] == 0
                for year_result in years
            )
        )
