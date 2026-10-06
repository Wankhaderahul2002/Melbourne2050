from copy import deepcopy


ABOUT_V3_CONTENT = {
    "hero": {
        "title": "About Melbourne Liveability",
        "heading": "Helping you make more informed choices about where to live",
        "description": (
            "Melbourne Liveability is an interactive decision-support platform "
            "designed to help young adults explore and compare areas across "
            "Greater Melbourne. It brings together information about housing, "
            "population, access to services, green space and other liveability "
            "factors, allowing users to explore areas based on what matters to "
            "them today and how conditions may change in the future."
        ),
    },
    "why_we_built_it": {
        "title": "Why We Built It",
        "paragraphs": [
            (
                "Choosing where to live involves trade-offs. An area may be more "
                "affordable but further from services, while another may offer "
                "better accessibility at a higher cost."
            ),
            (
                "The information needed to understand these trade-offs is often "
                "spread across different sources. Melbourne Liveability brings "
                "this information together in one place so users can explore, "
                "personalise and compare areas more easily."
            ),
        ],
    },
    "data": {
        "title": "Our Data",
        "heading": "Built using Australian and Victorian data",
        "description": (
            "Melbourne Liveability combines government and public datasets and "
            "aligns information to Australian Bureau of Statistics Statistical "
            "Area Level 2 (SA2) boundaries across Greater Melbourne."
        ),
        "sources": [
            {
                "id": "population",
                "factor_keys": ["population"],
                "label": "Population & SA2 boundaries",
                "organisation": "Australian Bureau of Statistics",
                "organisation_short": "ABS",
                "dataset_name": "<EXACT DATASET NAME FROM DATA TEAM>",
                "source_url": "<OFFICIAL SOURCE URL>",
                "data_period": "<YEAR OR PERIOD>",
                "geography": "SA2",
                "usage": "Population density and Greater Melbourne SA2 geography.",
                "notes": None,
            },
            {
                "id": "population_projection",
                "factor_keys": ["population"],
                "label": "Population projections",
                "organisation": "Victorian Government",
                "organisation_short": "VIF",
                "dataset_name": "Victoria in Future",
                "source_url": "<OFFICIAL VIF URL>",
                "data_period": "<PROJECTION PERIOD>",
                "geography": "<SOURCE GEOGRAPHY>",
                "usage": (
                    "Population projections used for future liveability scenarios."
                ),
                "notes": (
                    "Future values are projections rather than guaranteed outcomes."
                ),
            },
            {
                "id": "housing",
                "factor_keys": ["housing"],
                "label": "Housing & rental data",
                "organisation": "<EXACT ORGANISATION>",
                "organisation_short": "<SHORT NAME>",
                "dataset_name": "<EXACT RENTAL DATASET NAME>",
                "source_url": "<OFFICIAL SOURCE URL>",
                "data_period": "<YEAR OR PERIOD>",
                "geography": "<SOURCE GEOGRAPHY>",
                "usage": "Median weekly rent used for the housing factor.",
                "notes": "<NOTE ABOUT ESTIMATED VALUES IF APPLICABLE>",
            },
            {
                "id": "environment",
                "factor_keys": ["environment"],
                "label": "Environment & beach access",
                "organisation": "<EXACT ORGANISATION>",
                "organisation_short": "<SHORT NAME>",
                "dataset_name": "<EXACT DATASET NAME>",
                "source_url": "<OFFICIAL SOURCE URL>",
                "data_period": "<YEAR OR PERIOD>",
                "geography": "<SOURCE GEOGRAPHY>",
                "usage": "Distance from each SA2 area to the nearest beach.",
                "notes": None,
            },
            {
                "id": "green_space",
                "factor_keys": ["green_space"],
                "label": "Green space",
                "organisation": "<EXACT ORGANISATION>",
                "organisation_short": "<SHORT NAME>",
                "dataset_name": "<EXACT OPEN SPACE DATASET NAME>",
                "source_url": "<OFFICIAL SOURCE URL>",
                "data_period": "<YEAR OR PERIOD>",
                "geography": "<SOURCE GEOGRAPHY>",
                "usage": "Green space availability per resident.",
                "notes": None,
            },
            {
                "id": "education",
                "factor_keys": ["education"],
                "label": "Education",
                "organisation": "Victorian Government",
                "organisation_short": "<DEPARTMENT SHORT NAME>",
                "dataset_name": "<EXACT SCHOOL DATASET NAME>",
                "source_url": "<OFFICIAL SOURCE URL>",
                "data_period": "<YEAR OR PERIOD>",
                "geography": "<SOURCE GEOGRAPHY>",
                "usage": (
                    "School availability used to calculate schools per 10,000 "
                    "residents."
                ),
                "notes": None,
            },
            {
                "id": "healthcare",
                "factor_keys": ["healthcare"],
                "label": "Healthcare access",
                "organisation": "<EXACT ORGANISATION>",
                "organisation_short": "<SHORT NAME>",
                "dataset_name": "<EXACT HOSPITAL DATASET NAME>",
                "source_url": "<OFFICIAL SOURCE URL>",
                "data_period": "<YEAR OR PERIOD>",
                "geography": "<SOURCE GEOGRAPHY>",
                "usage": "Distance from each SA2 area to the nearest hospital.",
                "notes": None,
            },
            {
                "id": "transport",
                "factor_keys": ["transport"],
                "label": "Public transport",
                "organisation": "Public Transport Victoria",
                "organisation_short": "PTV",
                "dataset_name": "GTFS timetable data",
                "source_url": "<OFFICIAL PTV GTFS URL>",
                "data_period": "<REPRESENTATIVE TIMETABLE PERIOD>",
                "geography": "Greater Melbourne",
                "usage": (
                    "Weighted public transport departures per square kilometre."
                ),
                "notes": (
                    "Transport availability is based on current timetable data "
                    "and does not represent future infrastructure projects."
                ),
            },
        ],
        "methodology": {
            "label": "View data & methodology",
            "path": "/methodology",
        },
    },
    "results": {
        "title": "How to Understand Our Results",
        "items": [
            {
                "key": "personalised",
                "title": "Personalised, not universal",
                "description": (
                    "There is no single best area for everyone. Melbourne "
                    "Liveability uses your selected preferences and priorities "
                    "to evaluate how well different areas may suit your needs."
                ),
            },
            {
                "key": "no_data",
                "title": "No Data means No Data",
                "description": (
                    "If information required for a selected factor is unavailable, "
                    "it is identified as No Data rather than silently treated as "
                    "zero or ignored."
                ),
            },
            {
                "key": "projection",
                "title": "Projections are not predictions",
                "description": (
                    "Future results are based on available data, projections and "
                    "modelling assumptions. They are designed to help users explore "
                    "possible future conditions and should not be interpreted as "
                    "guaranteed outcomes."
                ),
            },
        ],
    },
    "project": {
        "title": "About the Project",
        "description": (
            "Melbourne Liveability was developed as part of FIT5120 Industry "
            "Experience at Monash University."
        ),
        "sdg": {
            "number": 11,
            "name": "Sustainable Cities and Communities",
            "description": (
                "The project supports United Nations Sustainable Development "
                "Goal 11 by making information about Melbourne's liveability "
                "easier to explore, understand and compare."
            ),
        },
    },
    "disclaimer": {
        "text": (
            "Melbourne Liveability is an educational and decision-support tool. "
            "Its scores and projections should not be interpreted as professional "
            "property, financial or planning advice."
        ),
    },
}


def get_about_v3_content():
    return deepcopy(ABOUT_V3_CONTENT)
