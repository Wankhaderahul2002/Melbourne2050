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
                "dataset_name": (
                    "Australian Statistical Geography Standard (ASGS) Edition 3 "
                    "— SA2 digital boundary files"
                ),
                "source_url": (
                    "https://www.abs.gov.au/statistics/standards/"
                    "australian-statistical-geography-standard-asgs/"
                    "edition-3-july-2021-june-2026/access-and-downloads/"
                    "digital-boundary-files"
                ),
                "data_period": "Edition 3, in force July 2021 – June 2026",
                "geography": "SA2",
                "usage": (
                    "Defines the 361 Greater Melbourne SA2 areas, their land area "
                    "in km² and their centroids. Land area is the denominator for "
                    "population density and transport service density; the "
                    "boundaries place every school, hospital, park and transport "
                    "stop in a suburb."
                ),
                "notes": None,
            },
            {
                "id": "population_projection",
                "factor_keys": ["population"],
                "label": "Population projections",
                "organisation": "Department of Transport and Planning, Victoria",
                "organisation_short": "VIF",
                "dataset_name": (
                    "Victoria in Future 2023 — "
                    "VIF2023_SA2_Pop_Hhold_Dwelling_Projections_to_2036_Release_2.xlsx"
                ),
                "source_url": (
                    "https://www.planning.vic.gov.au/guides-and-resources/"
                    "Data-spatial-and-insights/discover-and-access-planning-open-data/"
                    "victoria-in-future"
                ),
                "data_period": "Projections for 2021, 2026, 2031, 2036",
                "geography": "SA2",
                "usage": (
                    "Population for every suburb and year. Used directly for "
                    "density, as the per-resident denominator for green space and "
                    "education, and as the input to the healthcare and transport "
                    "projections."
                ),
                "notes": (
                    "Values past 2036 are our own damped extension and are flagged "
                    "as projected. Future values are projections rather than "
                    "guaranteed outcomes."
                ),
            },
            {
                "id": "housing",
                "factor_keys": ["housing"],
                "label": "Housing & rental data",
                "organisation": (
                    "Homes Victoria, Department of Families, Fairness and Housing"
                ),
                "organisation_short": "DFFH",
                "dataset_name": (
                    "Homes Victoria Rental Report — Moving annual rent by suburb, "
                    "September quarter 2025"
                ),
                "source_url": (
                    "https://www.dffh.vic.gov.au/publications/rental-report"
                ),
                "data_period": (
                    "Quarterly, March 2000 – September 2025 (103 quarters)"
                ),
                "geography": "DFFH suburb and town groupings (147 areas)",
                "usage": (
                    "Median weekly rent per suburb per year. The 103 quarters of "
                    "history train the rent forecast — the only factor with enough "
                    "history to model."
                ),
                "notes": (
                    "Around a third of suburbs have no name match and fall back to "
                    "the Melbourne median, flagged as estimated."
                ),
            },
            {
                "id": "environment",
                "factor_keys": ["environment"],
                "label": "Environment & beach access",
                "organisation": (
                    "Department of Energy, Environment and Climate Action, Victoria"
                ),
                "organisation_short": "DEECA",
                "dataset_name": "Beach Natural Features (Vicmap)",
                "source_url": (
                    "https://discover.data.vic.gov.au/dataset/"
                    "beach-natural-features"
                ),
                "data_period": "Current release",
                "geography": "Statewide polygon features",
                "usage": (
                    "Straight-line distance from each SA2 centroid to the nearest "
                    "beach. 1,262 beach features statewide, 602 within the Melbourne "
                    "area."
                ),
                "notes": (
                    "Beach locations do not change, so this factor is constant "
                    "across the timeline."
                ),
            },
            {
                "id": "green_space",
                "factor_keys": ["green_space"],
                "label": "Green space",
                "organisation": "Victorian Planning Authority",
                "organisation_short": "VPA",
                "dataset_name": "Open Space",
                "source_url": (
                    "https://discover.data.vic.gov.au/dataset/open-space"
                ),
                "data_period": "2019",
                "geography": "Open space parcels, attributed to councils",
                "usage": (
                    "Hectares of everyday public open space per 1,000 residents. "
                    "Of 38,810 parcels, 23,633 are counted (32,681 ha)."
                ),
                "notes": (
                    "Water bodies, conservation reserves and parcels over 50 ha "
                    "are excluded, so state forests do not make outer suburbs look "
                    "like parkland."
                ),
            },
            {
                "id": "education",
                "factor_keys": ["education"],
                "label": "Education",
                "organisation": "Department of Education, Victoria",
                "organisation_short": "DE",
                "dataset_name": "School Locations 2025",
                "source_url": (
                    "https://discover.data.vic.gov.au/dataset/school-locations-2025"
                ),
                "data_period": "2025",
                "geography": "Point locations",
                "usage": (
                    "Schools per 10,000 residents, counted by placing each school "
                    "inside an SA2 boundary. 1,381 open metropolitan schools fall "
                    "within Greater Melbourne."
                ),
                "notes": "The school count is held constant across the timeline.",
            },
            {
                "id": "healthcare",
                "factor_keys": ["healthcare"],
                "label": "Healthcare access",
                "organisation": "Australian Institute of Health and Welfare",
                "organisation_short": "AIHW",
                "dataset_name": "MyHospitals hospital locations (MyHospitals API)",
                "source_url": (
                    "https://www.aihw.gov.au/hospitals/other-resources/"
                    "myhospitals-api"
                ),
                "data_period": "Retrieved 2025",
                "geography": "Point locations",
                "usage": (
                    "Straight-line distance from each SA2 centroid to the nearest "
                    "open hospital, across 256 Victorian hospitals."
                ),
                "notes": (
                    "Distance is used rather than a count inside each suburb, which "
                    "previously left two thirds of suburbs with no meaningful value."
                ),
            },
            {
                "id": "transport",
                "factor_keys": ["transport"],
                "label": "Public transport",
                "organisation": "Transport Victoria / Public Transport Victoria",
                "organisation_short": "PTV",
                "dataset_name": "GTFS Schedule",
                "source_url": (
                    "https://opendata.transport.vic.gov.au/dataset/gtfs-schedule"
                ),
                "data_period": (
                    "One representative week, 12–18 October 2026, from the current "
                    "timetable"
                ),
                "geography": "Greater Melbourne",
                "usage": (
                    "Weighted departures per km² per week across regional train, "
                    "metro train, tram and bus. Of 24,918 stops with service, 21,353 "
                    "fall inside a Greater Melbourne SA2."
                ),
                "notes": (
                    "Based on the current timetable; future infrastructure is not "
                    "included."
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
                    "Unavailable values are marked as unavailable or No Data, not "
                    "recorded as zero. Suburbs missing a selected factor are not "
                    "silently averaged as if that value were zero."
                ),
            },
            {
                "key": "projection",
                "title": "Projections are not predictions",
                "description": (
                    "Victoria in Future projections stop at 2036, and rental "
                    "history ends in September 2025. Values after the available "
                    "source periods are modelled and flagged as projected in the "
                    "database. Future results are not guaranteed outcomes."
                ),
            },
            {
                "key": "constant_supply",
                "title": "Supply is held constant where we cannot know it",
                "description": (
                    "School, hospital and park/open-space supply is held constant "
                    "across the timeline where no reliable future dataset exists. "
                    "This is a modelling assumption, not a forecast of government "
                    "policy or infrastructure delivery."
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
