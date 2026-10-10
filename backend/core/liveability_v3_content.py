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
            (
                "No Data is not treated as zero and does not reduce an area's score."
            ),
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


class LiveabilityV3ContentError(ValueError):
    pass


def _validate_info_content(content):
    if not isinstance(content.get("getting_started", {}).get("steps"), list):
        raise LiveabilityV3ContentError("Liveability information steps missing.")

    if not isinstance(content.get("map_guide", {}).get("states"), list):
        raise LiveabilityV3ContentError("Liveability information map states missing.")

    if not isinstance(content.get("match_explainer", {}).get("details"), list):
        raise LiveabilityV3ContentError("Liveability information details missing.")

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
