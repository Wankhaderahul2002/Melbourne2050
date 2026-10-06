from copy import deepcopy


ABOUT_V3_CONTENT = {
    "hero": {
        "eyebrow": "About Melbourne Liveability",
        "heading": "More clarity. Better-informed choices.",
        "subheading": (
            "A place to understand your options. A clearer way to find your "
            "Melbourne."
        ),
        "description": (
            "Melbourne Liveability is an interactive decision-support platform "
            "for young adults exploring where to live across Greater Melbourne. "
            "Bring your priorities together, understand the trade-offs and "
            "compare areas that could suit your next chapter."
        ),
        "primary_action": {
            "label": "Explore Melbourne",
            "path": "/today",
        },
        "secondary_action": {
            "label": "Meet the team",
            "target": "team",
        },
        "priority_panel": {
            "eyebrow": "One city. Different priorities.",
            "heading": "Your priorities. Your Melbourne.",
            "description": "A good fit starts with what matters to you.",
            "factors": [
                "Population",
                "Housing",
                "Environment",
                "Healthcare",
                "Education",
                "Green Space",
                "Transport",
            ],
            "steps": [
                "Explore",
                "Personalise",
                "Compare",
            ],
        },
    },
    "section_navigation": [
        {
            "number": "01",
            "label": "Our purpose",
            "target": "purpose",
        },
        {
            "number": "02",
            "label": "Our team",
            "target": "team",
        },
        {
            "number": "03",
            "label": "Data & trust",
            "target": "data",
        },
        {
            "number": "04",
            "label": "Understanding results",
            "target": "results",
        },
    ],
    "purpose": {
        "eyebrow": "Why we built it",
        "heading": "Choosing where to live should feel less complicated.",
        "description": (
            "One area may be more affordable but further from services. Another "
            "may offer better accessibility at a higher cost. We bring the "
            "information and those trade-offs into one place."
        ),
        "cards": [
            {
                "key": "for_you",
                "eyebrow": "For you",
                "title": "A starting point for your next move.",
                "description": (
                    "For young adults planning to live in Melbourne—whether you "
                    "are getting to know the city, moving for study or work, or "
                    "considering a different area."
                ),
            },
            {
                "key": "priorities",
                "eyebrow": "Your priorities",
                "title": "Explore what matters to you.",
                "description": (
                    "Choose preferred conditions across seven factors and set "
                    "their importance. The map, area details and Top 5 help you "
                    "build a shortlist around your needs."
                ),
            },
            {
                "key": "trade_offs",
                "eyebrow": "Clearer trade-offs",
                "title": "Compare with more context.",
                "description": (
                    "Compare two areas using the same priorities and selected year. "
                    "Explore Today and future projections to understand their "
                    "relative strengths, weaknesses and trade-offs—not just a "
                    "single score."
                ),
            },
        ],
        "closing_text": (
            "Not a single “best” place for everyone. A clearer view of the places "
            "that could work for you."
        ),
    },
    "team": {
        "eyebrow": "The people behind the platform",
        "heading": "Five perspectives. One shared purpose.",
        "description": (
            "We bring together artificial intelligence, data science, information "
            "technology and business information systems to make Melbourne’s "
            "liveability easier to explore, understand and compare."
        ),
        "members": [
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
    },
    "project": {
        "eyebrow": "About the project",
        "heading": "Learning together. Building for Melbourne.",
        "description": (
            "Developed as part of FIT5120 Industry Experience at Monash University."
        ),
        "sdg_description": (
            "Our project supports United Nations Sustainable Development Goal 11 "
            "by making information about Melbourne’s liveability easier to "
            "explore, understand and compare."
        ),
        "sdg": {
            "number": 11,
            "name": "Sustainable Cities and Communities",
        },
    },
    "data": {
        "eyebrow": "Data & trust",
        "heading": "Know what is behind the information.",
        "description": (
            "The project’s source register brings together Australian and "
            "Victorian data for population, housing, services, green space and "
            "transport. Explore each source to understand what it contributes and "
            "any important limitations."
        ),
        "transparency": {
            "title": "A transparent source register",
            "description": (
                "Explore each source to understand where the information comes "
                "from, how it is used, its data period and geography, and any "
                "important modelling or data limitations."
            ),
        },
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
                    "in km² and their centroids. Land area is used for population "
                    "density and transport service density, while the boundaries "
                    "are used to spatially align schools, hospitals, open space and "
                    "transport stops."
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
                    "Provides population values for each SA2 and available "
                    "projection year. Population is used directly for density and "
                    "as the per-resident denominator for green space and education."
                ),
                "notes": (
                    "Values past 2036 are extended by the project model and are "
                    "flagged as projected. Future values are projections rather "
                    "than guaranteed outcomes."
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
                    "Median weekly rent per area per year. The available rental "
                    "history is used to model future rental values."
                ),
                "notes": (
                    "Around a third of areas have no direct name match and use the "
                    "Melbourne median as an estimated fallback. Estimated values "
                    "are explicitly flagged."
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
                    "Measures straight-line distance from each SA2 centroid to the "
                    "nearest beach. The source contains 1,262 beach features "
                    "statewide, with 602 within the Melbourne area."
                ),
                "notes": (
                    "Beach locations are treated as constant across the projection "
                    "timeline."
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
                    "Measures hectares of everyday public open space per 1,000 "
                    "residents. Of 38,810 parcels, 23,633 are included, representing "
                    "32,681 hectares."
                ),
                "notes": (
                    "Water bodies, conservation reserves and parcels over 50 "
                    "hectares are excluded so large state forests do not "
                    "disproportionately influence the measure."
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
                    "Measures schools per 10,000 residents by spatially assigning "
                    "each school to an SA2. There are 1,381 open metropolitan "
                    "schools within Greater Melbourne."
                ),
                "notes": (
                    "School supply is held constant across the projection timeline."
                ),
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
                    "Measures straight-line distance from each SA2 centroid to the "
                    "nearest open hospital using 256 Victorian hospital locations."
                ),
                "notes": (
                    "Distance is used rather than counting hospitals inside each "
                    "SA2, because many areas do not contain a hospital within their "
                    "boundary."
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
                    "Measures weighted scheduled public transport departures per "
                    "km² per week across regional train, metropolitan train, tram "
                    "and bus services."
                ),
                "notes": (
                    "The measure is based on the current timetable. Future "
                    "infrastructure projects are not included."
                ),
            },
        ],
        "methodology": {
            "title": "How to read this data and the results",
            "subtitle": (
                "Geography, personalised matching and future projections"
            ),
            "sections": [
                {
                    "key": "geography",
                    "title": "Geography",
                    "description": (
                        "Information is aligned to Australian Bureau of Statistics "
                        "Statistical Area Level 2 (SA2) areas across Greater "
                        "Melbourne."
                    ),
                },
                {
                    "key": "personalised_results",
                    "title": "Personalised results",
                    "description": (
                        "Each factor is represented by a neutral 0–100 position. "
                        "Your preferred condition is converted into a match, and "
                        "those matches are combined using your selected importance "
                        "weights to calculate a personalised liveability result."
                    ),
                },
                {
                    "key": "projections",
                    "title": "Future projections",
                    "description": (
                        "Future results use available source data and modelling "
                        "assumptions. They are designed to support exploration and "
                        "should not be interpreted as guaranteed future outcomes."
                    ),
                },
                {
                    "key": "missing_data",
                    "title": "Missing data",
                    "description": (
                        "If information required for a selected factor is "
                        "unavailable, it is shown as No Data. Missing information "
                        "is never silently treated as zero."
                    ),
                },
                {
                    "key": "limitations",
                    "title": "Modelling limitations",
                    "description": (
                        "Where reliable future supply data is unavailable, school, "
                        "hospital and open-space supply is held constant across the "
                        "timeline. Current public transport timetable data is also "
                        "held constant because future infrastructure delivery is "
                        "not modelled."
                    ),
                },
            ],
            "full_methodology": {
                "label": "View full methodology",
                "path": "/methodology",
            },
        },
    },
    "results": {
        "title": "How to Understand Our Results",
        "items": [
            {
                "key": "personalised",
                "title": "Personalised, not universal.",
                "description": (
                    "There is no single best area for everyone. Results help you "
                    "understand how well areas match your selected preferences and "
                    "priorities."
                ),
            },
            {
                "key": "no_data",
                "title": "No Data means No Data.",
                "description": (
                    "Unavailable information is not silently converted to zero. "
                    "Areas missing required selected-factor data are excluded from "
                    "the ranking."
                ),
            },
            {
                "key": "projection",
                "title": "Projections, not guarantees.",
                "description": (
                    "Future conditions involve assumptions and uncertainty. "
                    "Projections are designed to support exploration and should not "
                    "be interpreted as guaranteed outcomes."
                ),
            },
        ],
    },
    "cta": {
        "eyebrow": "Your next chapter starts with a question",
        "heading": "What matters most to you?",
        "description": "Bring your priorities. Explore the possibilities.",
        "primary_action": {
            "label": "Explore Melbourne Today",
            "path": "/today",
        },
        "secondary_action": {
            "label": "Explore Future Projections",
            "path": "/projection",
        },
    },
    "disclaimer": {
        "title": "Melbourne Liveability",
        "text": (
            "An educational and decision-support tool. Results and projections "
            "are not professional property, financial or planning advice."
        ),
        "back_action": {
            "label": "Back to Home",
            "path": "/",
        },
        "page_label": "08 / About Us",
    },
}


def get_about_v3_content():
    return deepcopy(ABOUT_V3_CONTENT)
