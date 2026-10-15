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


ITERATION_3_FACTOR_KEYS = (
    "population",
    "housing",
    "environment",
    "green_space",
    "education",
    "healthcare",
    "transport",
)

ITERATION_3_HOME_PAGE_CONTENT = {
  "project_name": "Melbourne Liveability",
  "page": {
    "title": "Melbourne Liveability",
    "description": "Explore personalised liveability across Greater Melbourne using current conditions and future projections.",
    "section_order": [
      "hero",
      "factors",
      "find_my_fit",
      "ai_assistant",
      "exploration",
      "timeline",
      "results_guide",
      "final_cta"
    ]
  },
  "hero": {
    "eyebrow": "YOUR MELBOURNE STARTING POINT",
    "title": "Find your fit.",
    "highlighted_title": "Explore your next move.",
    "description": "Set your preferences, explore personalised matches and compare Greater Melbourne areas using current conditions or future projections.",
    "supporting_text": "Melbourne is changing, and different areas experience that change differently.",
    "primary_cta": {
      "label": "Explore Today",
      "route": "/today"
    },
    "secondary_cta": {
      "label": "Explore Future Projections",
      "route": "/projection"
    },
    "preview": {
      "eyebrow": "START HERE",
      "title": "Greater Melbourne",
      "subtitle": "Seven factors · one personalised view",
      "show_map": True,
      "show_factor_chips": True,
      "show_selected_area_card": True,
      "show_score_preview": True,
      "show_ai_entry": True,
      "illustrative": True
    }
  },
  "factors": {
    "eyebrow": "START WITH WHAT SUITS YOU",
    "title": "Seven factors.",
    "highlighted_title": "Your priorities.",
    "description": "Choose the factors that matter, then describe the conditions that feel right for your next move.",
    "items": [
      {
        "key": "population",
        "label": "Population",
        "short_description": "Population density",
        "description": "Explore areas based on your preferred population density.",
        "order": 1
      },
      {
        "key": "housing",
        "label": "Housing",
        "short_description": "Weekly housing budget",
        "description": "Explore areas based on the maximum weekly housing cost that suits you.",
        "order": 2
      },
      {
        "key": "environment",
        "label": "Environment",
        "short_description": "Beach access",
        "description": "Explore areas based on your preferred proximity to the beach.",
        "order": 3
      },
      {
        "key": "green_space",
        "label": "Green Space",
        "short_description": "Access to greenery",
        "description": "Explore areas based on your preferred access to green space.",
        "order": 4
      },
      {
        "key": "education",
        "label": "Education",
        "short_description": "Nearby schools",
        "description": "Explore areas based on your preferred access to nearby schools.",
        "order": 5
      },
      {
        "key": "healthcare",
        "label": "Healthcare",
        "short_description": "Hospital access",
        "description": "Explore areas based on your preferred proximity to hospital services.",
        "order": 6
      },
      {
        "key": "transport",
        "label": "Transport",
        "short_description": "Public transport connectivity",
        "description": "Explore areas based on your preferred level of public transport connectivity.",
        "order": 7
      }
    ]
  },
  "find_my_fit": {
    "eyebrow": "MAKE THE RESULTS YOURS",
    "title": "Find My Fit,",
    "highlighted_title": "step by step.",
    "description": "Preferences describe suitable conditions. Importance controls how strongly each included factor influences your personalised result.",
    "steps": [
      {
        "order": 1,
        "key": "factors",
        "label": "Choose factors",
        "title": "Include what matters",
        "description": "Choose which of the seven liveability factors should contribute to your personalised result.",
        "preview": {
          "type": "factor_selection",
          "show_example": True
        }
      },
      {
        "order": 2,
        "key": "preferences",
        "label": "Set preferences",
        "title": "Describe suitable conditions",
        "description": "Set the conditions that suit you across population, housing, environment, green space, education, healthcare and transport.",
        "preview": {
          "type": "preference_sliders",
          "show_example": True
        }
      },
      {
        "order": 3,
        "key": "importance",
        "label": "Fine-tune importance",
        "title": "Adjust each factor's influence",
        "description": "Set importance from 1 to 5 to control how strongly each included factor contributes to your personalised result.",
        "preview": {
          "type": "importance_sliders",
          "show_example": True
        }
      }
    ],
    "importance": {
      "min": 1,
      "max": 5,
      "default": 3
    },
    "interaction_note": "Changing your selected factors, preferences or importance updates your personalised results."
  },
  "ai_assistant": {
    "eyebrow": "AI LIVEABILITY ASSISTANT",
    "title": "Ask a question.",
    "highlighted_title": "Find your next step.",
    "description": "Explore Melbourne in everyday language with an assistant designed to explain results, refine your priorities and guide your next step.",
    "capabilities": [
      {
        "order": 1,
        "key": "understand",
        "title": "Understand the results",
        "description": "Explain personalised scores, factor matches, supported years and projection uncertainty in plain language."
      },
      {
        "order": 2,
        "key": "find",
        "title": "Find places that fit",
        "description": "Use your current preferences and supported constraints to explain recommended areas and other suitable matches."
      },
      {
        "order": 3,
        "key": "compare",
        "title": "Compare and explore",
        "description": "Compare areas using the same selected factors, preferences, importance and year."
      },
      {
        "order": 4,
        "key": "guide",
        "title": "Guide the map",
        "description": "Supported requests can select an area, change the year or active factors, show recommended areas and reset the view."
      }
    ],
    "example_questions": [
      "Why does this area match my preferences?",
      "Compare my top two areas.",
      "How does this area change by 2042?",
      "Show me areas that fit my current preferences."
    ],
    "grounding_message": "Designed to use Melbourne Liveability data, flag missing information and explain uncertainty rather than invent results.",
    "cta": {
      "label": "Ask Melbourne AI Guide",
      "action": "open_ai_assistant"
    }
  },
  "exploration": {
    "eyebrow": "EXPLORE YOUR MATCHES",
    "title": "Shortlist clearly.",
    "highlighted_title": "Compare fairly.",
    "description": "Your map, recommendations and comparisons use the same active factors, preferences, importance and year.",
    "top_areas": {
      "eyebrow": "TOP 5",
      "title": "Top 5 Recommended Areas",
      "description": "Eligible areas are ranked by personalised Liveability Score. Where scores are equal, the area closer to Melbourne CBD ranks higher.",
      "features": [
        "Personalised ranking",
        "Liveability Score",
        "Area selection",
        "Add directly to comparison"
      ]
    },
    "comparison": {
      "eyebrow": "COMPARE A / B",
      "title": "Two areas, one shared view",
      "description": "Compare two areas using the same settings and year, including overall score, rank, distance to the CBD and factor matches.",
      "features": [
        "Shared selected factors",
        "Shared preferences",
        "Shared importance",
        "Shared year",
        "Side-by-side factor matches"
      ]
    }
  },
  "timeline": {
    "eyebrow": "CHOOSE YOUR TIME VIEW",
    "title": "Today's picture.",
    "highlighted_title": "Future possibilities.",
    "description": "Changing your settings or year updates the map, personalised results and Top 5 together.",
    "current_year": 2026,
    "years": [
      {
        "year": 2026,
        "type": "current",
        "label": "Today"
      },
      {
        "year": 2027,
        "type": "projection",
        "label": "Projection"
      },
      {
        "year": 2032,
        "type": "projection",
        "label": "Projection"
      },
      {
        "year": 2037,
        "type": "projection",
        "label": "Projection"
      },
      {
        "year": 2042,
        "type": "projection",
        "label": "Projection"
      },
      {
        "year": 2047,
        "type": "projection",
        "label": "Projection"
      },
      {
        "year": 2052,
        "type": "projection",
        "label": "Projection"
      }
    ],
    "projection_message": "Future results are projections based on available data and assumptions. They indicate possibilities, not guaranteed outcomes.",
    "actions": [
      {
        "order": 1,
        "eyebrow": "CURRENT CONDITIONS",
        "title": "Today",
        "description": "Explore current 2026 conditions using your selected settings.",
        "label": "Explore Today",
        "route": "/today"
      },
      {
        "order": 2,
        "eyebrow": "SIX FUTURE YEARS",
        "title": "Future Projections",
        "description": "Explore projected results across six supported future years.",
        "label": "Explore Projections",
        "route": "/projection"
      }
    ]
  },
  "results_guide": {
    "eyebrow": "READ YOUR RESULTS",
    "title": "Higher match means closer to",
    "highlighted_title": "your preferences.",
    "description": "Factor matches show how closely an area fits each preference. Importance changes how strongly each included factor influences the overall result.",
    "states": [
      {
        "key": "low",
        "label": "Low",
        "source": "config.result_bands"
      },
      {
        "key": "medium",
        "label": "Medium",
        "source": "config.result_bands"
      },
      {
        "key": "high",
        "label": "High",
        "source": "config.result_bands"
      },
      {
        "key": "outside_preferred_range",
        "label": "Outside preferred range"
      },
      {
        "key": "no_data",
        "label": "No Data"
      }
    ],
    "outside_preferred_range_note": "Outside preferred range means an optional hard limit excluded the area from ranking.",
    "no_data_note": "No Data means required information is unavailable. It does not mean zero.",
    "about_cta": {
      "label": "Learn about the project, data and methodology",
      "route": "/about"
    }
  },
  "final_cta": {
    "eyebrow": "READY TO EXPLORE?",
    "title": "What does liveability",
    "highlighted_title": "look like for you?",
    "description": "Set your preferences and explore Greater Melbourne from current conditions in 2026 through supported future projections.",
    "primary_cta": {
      "label": "Explore Today",
      "route": "/today"
    },
    "secondary_cta": {
      "label": "Explore Future Projections",
      "route": "/projection"
    }
  }
}


def get_home_page_content():
    return deepcopy(HOME_PAGE_CONTENT)


def get_iteration_2_home_page_content():
    return deepcopy(ITERATION_2_HOME_PAGE_CONTENT)


def get_iteration_3_home_page_content():
    return deepcopy(ITERATION_3_HOME_PAGE_CONTENT)
