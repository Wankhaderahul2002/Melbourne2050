from copy import deepcopy

from .liveability_constants import (
    CURRENT_YEAR,
    PROJECTION_YEARS,
    SUPPORTED_YEARS,
    WEIGHT_DEFAULT,
    WEIGHT_MAX,
    WEIGHT_MIN,
)


LIVEABILITY_V3_FACTOR_KEYS = (
    "population",
    "housing",
    "environment",
    "green_space",
    "education",
    "healthcare",
    "transport",
)

LIVEABILITY_V3_IMPORTANCE_LABELS = {
    "1": "Very low",
    "2": "Low",
    "3": "Moderate",
    "4": "High",
    "5": "Very high",
}

LIVEABILITY_V3_RESULT_BANDS = [
    {"key": "low", "label": "Low", "min": 0, "max": 45},
    {"key": "medium", "label": "Medium", "min": 46, "max": 75},
    {"key": "high", "label": "High", "min": 76, "max": 100},
]

_IMPORTANCE = {
    "min": WEIGHT_MIN,
    "max": WEIGHT_MAX,
    "step": 1,
    "default": WEIGHT_DEFAULT,
}


def _option(key, label, order, target_position):
    return {
        "key": key,
        "label": label,
        "order": order,
        "target_position": target_position,
        "user_value": None,
    }


LIVEABILITY_V3_DATABASE_OPTION_FACTOR_KEYS = (
    "environment",
    "green_space",
    "education",
    "healthcare",
    "transport",
)

LIVEABILITY_V3_CONFIGURED_OPTIONS = {
    factor_key: []
    for factor_key in LIVEABILITY_V3_DATABASE_OPTION_FACTOR_KEYS
}


LIVEABILITY_V3_FACTORS = [
    {
        "key": "population",
        "label": "Population",
        "order": 1,
        "default_selected": True,
        "metric": "DENSITY_PER_SQKM",
        "unit": "people/km2",
        "match_type": "closest",
        "axis": {
            "low_label": "Lower density",
            "high_label": "Higher density",
            "position_100_meaning": "Most densely populated",
        },
        "options": [
            _option("low", "Low", 1, 0),
            _option("medium", "Medium", 2, 50),
            _option("high", "High", 3, 100),
        ],
        "importance": _IMPORTANCE,
    },
    {
        "key": "housing",
        "label": "Housing",
        "order": 2,
        "default_selected": True,
        "metric": "MEDIAN_WEEKLY_RENT",
        "unit": "AUD/week",
        "match_type": "at_most",
        "user_input": {
            "type": "currency",
            "label": "Preferred maximum weekly rent",
            "unit": "AUD/week",
        },
        "importance": _IMPORTANCE,
    },
    {
        "key": "environment",
        "label": "Environment",
        "order": 3,
        "default_selected": True,
        "metric": "KM_TO_BEACH",
        "unit": "km",
        "match_type": "closest",
        "options": LIVEABILITY_V3_CONFIGURED_OPTIONS["environment"],
        "importance": _IMPORTANCE,
    },
    {
        "key": "green_space",
        "label": "Green Space",
        "order": 4,
        "default_selected": True,
        "metric": "GREEN_HA_PER_1000",
        "unit": "ha/1,000 residents",
        "match_type": "closest",
        "options": LIVEABILITY_V3_CONFIGURED_OPTIONS["green_space"],
        "importance": _IMPORTANCE,
    },
    {
        "key": "education",
        "label": "Education",
        "order": 5,
        "default_selected": True,
        "metric": "SCHOOLS_PER_10K",
        "unit": "schools/10,000 residents",
        "match_type": "closest",
        "options": LIVEABILITY_V3_CONFIGURED_OPTIONS["education"],
        "importance": _IMPORTANCE,
    },
    {
        "key": "healthcare",
        "label": "Healthcare",
        "order": 6,
        "default_selected": True,
        "metric": "KM_TO_HOSPITAL",
        "unit": "km",
        "match_type": "closest",
        "options": LIVEABILITY_V3_CONFIGURED_OPTIONS["healthcare"],
        "importance": _IMPORTANCE,
    },
    {
        "key": "transport",
        "label": "Transport",
        "order": 7,
        "default_selected": True,
        "metric": "PT_DEPARTURES_PER_SQKM",
        "unit": "weighted departures/km2/week",
        "match_type": "closest",
        "options": LIVEABILITY_V3_CONFIGURED_OPTIONS["transport"],
        "importance": _IMPORTANCE,
    },
]

LIVEABILITY_V3_FILTERS = [
    {
        "key": "max_weekly_rent",
        "label": "Maximum weekly rent",
        "operator": "lte",
        "source": {"type": "factor", "factor": "housing", "field": "value"},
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
        "source": {"type": "factor", "factor": "healthcare", "field": "value"},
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
        "source": {"type": "factor", "factor": "environment", "field": "value"},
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
]

LIVEABILITY_V3_CONFIG = {
    "current_year": CURRENT_YEAR,
    "supported_years": SUPPORTED_YEARS,
    "projection_years": PROJECTION_YEARS,
    "factors": LIVEABILITY_V3_FACTORS,
    "importance_labels": LIVEABILITY_V3_IMPORTANCE_LABELS,
    "filters": LIVEABILITY_V3_FILTERS,
    "result_bands": LIVEABILITY_V3_RESULT_BANDS,
    "recommendation": {
        "label": "Recommended",
        "top_n": 5,
        "primary_sort": {
            "field": "personalised_liveability",
            "direction": "desc",
        },
        "tie_breaker": {"field": "km_from_cbd", "direction": "asc"},
    },
}

LIVEABILITY_V3_INFO = {
    "title": "Map Guide",
    "subtitle": "Understand how to use Melbourne Liveability.",
    "sections": [
        {
            "key": "getting_started",
            "title": "Getting Started",
            "order": 1,
            "content": [
                "Choose preferences for the liveability factors that matter to you.",
                "Use Find My Fit to set optional must-haves and tune importance.",
                "Explore the map, Top 5 areas and area comparison.",
            ],
        },
        {
            "key": "how_results_work",
            "title": "How Results Work",
            "order": 2,
            "content": [
                "Position is a neutral 0-100 location on a factor range, not a universal score.",
                "Match describes how well an area's position fits your selected preference.",
                (
                    "Importance controls how strongly each selected factor "
                    "contributes to your personalised result."
                ),
                "No Data is unavailable information and is never treated as zero.",
                "Future values are projections, not guaranteed outcomes.",
            ],
        },
    ],
    "factors": [
        {"key": key, "label": label}
        for key, label in (
            ("population", "Population"),
            ("housing", "Housing"),
            ("environment", "Environment"),
            ("green_space", "Green Space"),
            ("education", "Education"),
            ("healthcare", "Healthcare"),
            ("transport", "Transport"),
        )
    ],
}


class LiveabilityV3ContentError(ValueError):
    pass


def _validate_info_content(content):
    if not isinstance(content.get("sections"), list):
        raise LiveabilityV3ContentError("Liveability information sections missing.")

    if not isinstance(content.get("factors"), list):
        raise LiveabilityV3ContentError("Liveability information factors missing.")


def get_liveability_v3_config(configured_options=None):
    config = deepcopy(LIVEABILITY_V3_CONFIG)

    if configured_options is None:
        return config

    factors_by_key = {
        factor["key"]: factor
        for factor in config["factors"]
    }
    for factor_key in LIVEABILITY_V3_DATABASE_OPTION_FACTOR_KEYS:
        factors_by_key[factor_key]["options"] = deepcopy(
            configured_options.get(factor_key, [])
        )

    return config


def get_liveability_v3_info():
    content = deepcopy(LIVEABILITY_V3_INFO)
    _validate_info_content(content)
    return content
