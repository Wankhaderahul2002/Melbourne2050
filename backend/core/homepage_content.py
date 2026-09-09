from copy import deepcopy


HOME_PAGE_CONTENT = {
    "project_name": "Melbourne Liveability",
    "data_label": "OPEN DATA",
    "start_year": 2026,
    "end_year": 2052,
    "hero": {
        "title": "Find the Melbourne area that fits your life.",
        "description": (
            "This platform helps people explore suitable places to live across "
            "Greater Melbourne using population, housing and climate information."
        ),
    },
    "dimensions": [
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
    "tutorial": {
        "title": "Three steps to your result",
        # TODO: Replace with the final hosted looping-video URL.
        "media_url": "",
        "steps": [
            "Adjust requirements",
            "Choose a year",
            "Select an area",
        ],
    },
    "discovery_cards": [
        {
            "order": 1,
            "title": "Find areas that fit you",
            "description": (
                "Set your requirements to explore Melbourne areas that match "
                "your priorities."
            ),
        },
        {
            "order": 2,
            "title": "Understand each area",
            "description": (
                "Compare population, housing and climate conditions across "
                "Melbourne."
            ),
        },
        {
            "order": 3,
            "title": "Look ahead to 2050",
            "description": (
                "Explore how Melbourne’s liveability conditions are projected "
                "to change toward 2050."
            ),
        },
    ],
}


ITERATION_2_FACTOR_KEYS = (
    "population",
    "housing",
    "climate",
    "healthcare",
    "schools",
    "green_space",
)

ITERATION_2_HOME_PAGE_CONTENT = {
    "project_name": "Melbourne Liveability",
    "hero": {
        "eyebrow": "MELBOURNE LIVEABILITY",
        "title": "Explore Melbourne through",
        "highlighted_title": "what matters to you.",
        "description": (
            "Compare liveability across Greater Melbourne using six connected "
            "factors. Explore current conditions from 2026 and projected "
            "possibilities through 2052—then shape the view around your own "
            "priorities."
        ),
        "primary_cta": {
            "label": "Explore Melbourne Today",
            "route": "/today",
        },
        "secondary_cta": {
            "label": "Explore Future Melbourne",
            "route": "/projection",
        },
    },
    "factors": [
        {
            "key": "population",
            "label": "Population",
            "short_description": "People & growth",
            "description": "Population conditions, growth and population pressure.",
            "order": 1,
        },
        {
            "key": "housing",
            "label": "Housing",
            "short_description": "Housing conditions",
            "description": (
                "Housing conditions, availability and the overall housing "
                "environment."
            ),
            "order": 2,
        },
        {
            "key": "climate",
            "label": "Climate",
            "short_description": "Climate & environment",
            "description": (
                "Climate and environmental conditions and related environmental "
                "pressure."
            ),
            "order": 3,
        },
        {
            "key": "healthcare",
            "label": "Healthcare",
            "short_description": "Services & access",
            "description": (
                "Access to and coverage of healthcare services, clinics or "
                "hospitals."
            ),
            "order": 4,
        },
        {
            "key": "schools",
            "label": "Schools",
            "short_description": "Education access",
            "description": "School density and accessibility to education facilities.",
            "order": 5,
        },
        {
            "key": "green_space",
            "label": "Green Space",
            "short_description": "Parks & open space",
            "description": (
                "The amount or accessibility of parks, open spaces and green "
                "areas."
            ),
            "order": 6,
        },
    ],
    "why_liveability": {
        "eyebrow": "WHY LIVEABILITY MATTERS",
        "title": "Melbourne is changing.",
        "highlighted_title": "Different areas experience it differently.",
        "description": (
            "Population growth, housing conditions, climate pressure, access to "
            "healthcare and schools, and green space do not affect every part "
            "of Melbourne in the same way. This platform helps you explore "
            "which areas better align with the way you want to live."
        ),
        "closing_message": (
            "Liveability is not only about the data. What matters most depends "
            "on you."
        ),
    },
    "priorities_demo": {
        "eyebrow": "YOUR PRIORITIES",
        "title": "Liveability means something different to everyone.",
        "description": (
            "Two people can look at the same suburb and value it differently. "
            "Factor data remains fixed; your 1–5 priorities change how strongly "
            "each selected factor contributes to the overall score."
        ),
        "tutorial": {
            "eyebrow": "INTERACTIVE TUTORIAL",
            "title": "Adjust what matters to you.",
            "instruction": (
                "Move a priority slider and see how your Liveability Score "
                "responds."
            ),
            "min_priority": 1,
            "max_priority": 5,
            "default_priority": 3,
            "demo_interval_ms": 3000,
        },
        "example_factor_scores": {
            "population": 72,
            "housing": 61,
            "climate": 84,
            "healthcare": 68,
            "schools": 75,
            "green_space": 70,
        },
        "default_priorities": {
            "population": 3,
            "housing": 3,
            "climate": 3,
            "healthcare": 3,
            "schools": 3,
            "green_space": 3,
        },
        "result": {
            "title": "Your Liveability Score.",
            "explanation_title": "Same suburb. Same underlying factor data.",
            "explanation": (
                "Different priorities can produce a different overall score. A "
                "high priority does not change a suburb's underlying "
                "performance."
            ),
            "cta": {
                "label": "Explore Melbourne Today",
                "route": "/today",
            },
        },
    },
    "how_it_works": {
        "eyebrow": "HOW IT WORKS",
        "title": "From your priorities to your view of Melbourne.",
        "description": (
            "You do not need to understand the data or scoring before you "
            "begin. The experience is designed around three simple steps."
        ),
        "steps": [
            {
                "order": 1,
                "title": "Set priorities",
                "description": (
                    "Choose how important each of the six liveability factors "
                    "is to you."
                ),
            },
            {
                "order": 2,
                "title": "Explore Melbourne",
                "description": (
                    "Search, pan, zoom, select an area or review the Top 5 "
                    "ranking."
                ),
            },
            {
                "order": 3,
                "title": "Understand results",
                "description": (
                    "Compare underlying factor scores with your personalised "
                    "overall score."
                ),
            },
        ],
    },
    "timeline": {
        "eyebrow": "TODAY + FUTURE",
        "title": "Explore Melbourne across time.",
        "description": (
            "Start with current 2026 conditions, then explore projected "
            "changes. Future results are projections—not guaranteed outcomes."
        ),
        "years": [
            {
                "year": 2026,
                "type": "current",
                "label": "Today",
            },
            {
                "year": 2027,
                "type": "projection",
                "label": "Projection",
            },
            {
                "year": 2032,
                "type": "projection",
                "label": "Projection",
            },
            {
                "year": 2037,
                "type": "projection",
                "label": "Projection",
            },
            {
                "year": 2042,
                "type": "projection",
                "label": "Projection",
            },
            {
                "year": 2047,
                "type": "projection",
                "label": "Projection",
            },
            {
                "year": 2052,
                "type": "projection",
                "label": "Projection",
            },
        ],
        "animation_interval_ms": 1200,
        "actions": [
            {
                "order": 1,
                "eyebrow": "MELBOURNE TODAY",
                "label": "Explore current conditions",
                "route": "/today",
            },
            {
                "order": 2,
                "eyebrow": "FUTURE MELBOURNE",
                "label": "Explore projected change",
                "route": "/projection",
            },
        ],
    },
    "transparency": {
        "eyebrow": "DESIGNED FOR EXPLORATION",
        "title": "Understand the result.",
        "highlighted_title": "Not just the score.",
        "description": (
            "Melbourne Liveability is designed to help you compare areas and "
            "explore possibilities—not to tell you where you should live."
        ),
        "principles": [
            {
                "order": 1,
                "title": "Data transparency",
                "description": (
                    "Existing conditions are based on data used to compare "
                    "Greater Melbourne areas."
                ),
            },
            {
                "order": 2,
                "title": "Transparent scoring",
                "description": "Six factor scores and your priorities remain visible.",
            },
            {
                "order": 3,
                "title": "Your priorities",
                "description": (
                    "The overall score responds to how important each factor is "
                    "to you."
                ),
            },
            {
                "order": 4,
                "title": "Missing data stays visible",
                "description": (
                    "No Data is shown as unavailable, never as a misleading "
                    "zero."
                ),
            },
        ],
    },
    "final_cta": {
        "eyebrow": "READY TO EXPLORE?",
        "title": "What does liveability",
        "highlighted_title": "look like for you?",
        "description": "Set your priorities and explore Greater Melbourne from 2026 to 2052.",
        "primary_cta": {
            "label": "Explore Melbourne Today",
            "route": "/today",
        },
        "secondary_cta": {
            "label": "Explore Future Melbourne",
            "route": "/projection",
        },
    },
}


def get_home_page_content():
    return deepcopy(HOME_PAGE_CONTENT)


def get_iteration_2_home_page_content():
    return deepcopy(ITERATION_2_HOME_PAGE_CONTENT)
