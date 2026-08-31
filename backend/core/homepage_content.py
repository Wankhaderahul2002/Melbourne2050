from copy import deepcopy


HOME_PAGE_CONTENT = {
    "project_name": "Melbourne Liveability",
    "data_label": "OPEN DATA",
    "start_year": 2026,
    "end_year": 2050,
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


def get_home_page_content():
    return deepcopy(HOME_PAGE_CONTENT)
