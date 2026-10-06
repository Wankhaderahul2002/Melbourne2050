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
    "climate",
    "healthcare",
    "schools",
    "green_space",
)

LIVEABILITY_V3_PRIORITY_LABELS = {
    "1": "Very low",
    "2": "Low",
    "3": "Moderate",
    "4": "High",
    "5": "Very high",
}

LIVEABILITY_V3_SCORE_CATEGORIES = [
    {
        "key": "low",
        "label": "Low",
        "min": 0,
        "max": 45,
    },
    {
        "key": "medium",
        "label": "Medium",
        "min": 46,
        "max": 75,
    },
    {
        "key": "high",
        "label": "High",
        "min": 76,
        "max": 100,
    },
]

LIVEABILITY_V3_FACTORS = [
    {
        "key": "population",
        "label": "Population",
        "description": "Population conditions, growth and population pressure.",
        "default_selected": True,
        "priority": {
            "min": WEIGHT_MIN,
            "max": WEIGHT_MAX,
            "default": WEIGHT_DEFAULT,
        },
    },
    {
        "key": "housing",
        "label": "Housing",
        "description": (
            "Housing conditions, availability and the overall housing "
            "environment."
        ),
        "default_selected": True,
        "priority": {
            "min": WEIGHT_MIN,
            "max": WEIGHT_MAX,
            "default": WEIGHT_DEFAULT,
        },
    },
    {
        "key": "climate",
        "label": "Climate",
        "description": "Climate resilience and environmental conditions.",
        "default_selected": True,
        "priority": {
            "min": WEIGHT_MIN,
            "max": WEIGHT_MAX,
            "default": WEIGHT_DEFAULT,
        },
    },
    {
        "key": "healthcare",
        "label": "Healthcare",
        "description": "Access to healthcare services and facilities.",
        "default_selected": True,
        "priority": {
            "min": WEIGHT_MIN,
            "max": WEIGHT_MAX,
            "default": WEIGHT_DEFAULT,
        },
    },
    {
        "key": "schools",
        "label": "Schools",
        "description": "Accessibility to education facilities.",
        "default_selected": True,
        "priority": {
            "min": WEIGHT_MIN,
            "max": WEIGHT_MAX,
            "default": WEIGHT_DEFAULT,
        },
    },
    {
        "key": "green_space",
        "label": "Green Space",
        "description": "Access to parks, open spaces and green areas.",
        "default_selected": True,
        "priority": {
            "min": WEIGHT_MIN,
            "max": WEIGHT_MAX,
            "default": WEIGHT_DEFAULT,
        },
    },
]

LIVEABILITY_V3_CONFIG = {
    "current_year": CURRENT_YEAR,
    "supported_years": SUPPORTED_YEARS,
    "projection_years": PROJECTION_YEARS,
    "factors": LIVEABILITY_V3_FACTORS,
    "priority_labels": LIVEABILITY_V3_PRIORITY_LABELS,
    "scoring": {
        "method": "weighted_average_selected_factors",
        "rounding": "nearest_integer",
        "min_score": 0,
        "max_score": 100,
        "categories": LIVEABILITY_V3_SCORE_CATEGORIES,
        "missing_data_label": "No Data",
    },
    "recommendation": {
        "label": "Recommended",
        "top_n": 5,
        "primary_sort": {
            "field": "liveability_score",
            "direction": "desc",
        },
        "tie_breaker": {
            "field": "km_from_cbd",
            "direction": "asc",
        },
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
                "Select the liveability factors that matter to you.",
                "Adjust the priority of each selected factor from 1 to 5.",
                (
                    "Explore Greater Melbourne areas directly on the map or by "
                    "using search."
                ),
                (
                    "Use the Top 5 Recommended Areas to identify areas that "
                    "best match your selected factors and priorities."
                ),
            ],
        },
        {
            "key": "factor_selection",
            "title": "Selecting Liveability Factors",
            "order": 2,
            "content": [
                (
                    "The six liveability factors are Population, Housing, "
                    "Climate, Healthcare, Schools and Green Space."
                ),
                (
                    "Only selected factors are included in your personalised "
                    "Liveability Score."
                ),
                (
                    "Deselecting a factor removes it from the calculation but "
                    "does not change its underlying area data."
                ),
            ],
        },
        {
            "key": "priorities",
            "title": "Setting Priorities",
            "order": 3,
            "content": [
                (
                    "Priority values represent how important each selected "
                    "factor is to you."
                ),
                "Priority values range from 1 to 5.",
                (
                    "Changing a priority changes how strongly that factor "
                    "contributes to the overall Liveability Score."
                ),
                (
                    "Changing a priority does not change the underlying factor "
                    "score for an area."
                ),
            ],
            "priority_scale": [
                {
                    "value": 1,
                    "label": "Very low",
                },
                {
                    "value": 2,
                    "label": "Low",
                },
                {
                    "value": 3,
                    "label": "Moderate",
                },
                {
                    "value": 4,
                    "label": "High",
                },
                {
                    "value": 5,
                    "label": "Very high",
                },
            ],
        },
        {
            "key": "scores",
            "title": "Understanding Liveability Scores",
            "order": 4,
            "content": [
                (
                    "Factor scores and the overall Liveability Score use a "
                    "0–100 scale."
                ),
                (
                    "The overall Liveability Score is calculated from the "
                    "selected factors and their priority values."
                ),
                (
                    "No Data represents unavailable information and is "
                    "separate from the numeric score scale."
                ),
            ],
            "score_categories": LIVEABILITY_V3_SCORE_CATEGORIES,
            "missing_data_label": "No Data",
        },
        {
            "key": "recommended_areas",
            "title": "Top 5 Recommended Areas",
            "order": 5,
            "content": [
                (
                    "The Top 5 Recommended Areas are the five eligible Greater "
                    "Melbourne areas with the highest personalised "
                    "Liveability Scores."
                ),
                (
                    "Areas are ranked primarily by Liveability Score from "
                    "highest to lowest."
                ),
                (
                    "If two or more areas have the same Liveability Score, the "
                    "area closest to Melbourne CBD is ranked higher."
                ),
                (
                    "Recommended is a ranking designation and is not a "
                    "separate score category."
                ),
            ],
        },
        {
            "key": "future",
            "title": "Future Melbourne",
            "order": 6,
            "content": [
                (
                    "Future results are projections rather than guaranteed "
                    "outcomes."
                ),
                "Projection years are 2027, 2032, 2037, 2042, 2047 and 2052.",
                (
                    "Changing the projection year updates the factor data used "
                    "for the selected year while preserving the user's "
                    "selected factors and priorities."
                ),
            ],
        },
        {
            "key": "geography",
            "title": "Greater Melbourne Areas",
            "order": 7,
            "content": [
                (
                    "Melbourne Liveability uses Australian Bureau of "
                    "Statistics Australian Statistical Geography Standard "
                    "Statistical Area Level 2 boundaries."
                ),
                "These are referred to as areas throughout the platform.",
                (
                    "The SA2 code is used internally to consistently match map "
                    "boundaries and liveability data."
                ),
            ],
        },
        {
            "key": "data_transparency",
            "title": "Data and Limitations",
            "order": 8,
            "content": [
                (
                    "Melbourne Liveability is designed to support exploration "
                    "and comparison rather than tell users where they should "
                    "live."
                ),
                (
                    "Underlying factor scores remain separate from "
                    "user-selected priorities."
                ),
                (
                    "Unavailable observations are displayed as No Data and are "
                    "never treated as zero."
                ),
                (
                    "Projected values should not be interpreted as certain "
                    "future outcomes."
                ),
            ],
        },
    ],
    "factors": [
        {
            "key": "population",
            "label": "Population",
            "description": "Population conditions, growth and population pressure.",
            "higher_score_meaning": (
                "A higher score indicates more favourable population-related "
                "liveability conditions."
            ),
        },
        {
            "key": "housing",
            "label": "Housing",
            "description": (
                "Housing conditions, availability and the overall housing "
                "environment."
            ),
            "higher_score_meaning": (
                "A higher score indicates more favourable housing conditions."
            ),
        },
        {
            "key": "climate",
            "label": "Climate",
            "description": "Climate resilience and environmental conditions.",
            "higher_score_meaning": (
                "A higher score indicates more favourable climate-related "
                "conditions."
            ),
        },
        {
            "key": "healthcare",
            "label": "Healthcare",
            "description": "Access to healthcare services and facilities.",
            "higher_score_meaning": (
                "A higher score indicates better access to healthcare services."
            ),
        },
        {
            "key": "schools",
            "label": "Schools",
            "description": "Accessibility to education facilities.",
            "higher_score_meaning": (
                "A higher score indicates better access to schools."
            ),
        },
        {
            "key": "green_space",
            "label": "Green Space",
            "description": "Access to parks, open spaces and green areas.",
            "higher_score_meaning": (
                "A higher score indicates better access to green space."
            ),
        },
    ],
}


class LiveabilityV3ContentError(ValueError):
    pass


def _validate_info_content(content):
    if not isinstance(content.get("sections"), list):
        raise LiveabilityV3ContentError("Liveability information sections missing.")

    if not isinstance(content.get("factors"), list):
        raise LiveabilityV3ContentError("Liveability information factors missing.")


def get_liveability_v3_config():
    return deepcopy(LIVEABILITY_V3_CONFIG)


def get_liveability_v3_info():
    content = deepcopy(LIVEABILITY_V3_INFO)
    _validate_info_content(content)

    return content
