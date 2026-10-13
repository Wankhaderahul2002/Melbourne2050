const devHome = {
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
      "show_map": true,
      "show_factor_chips": true,
      "show_selected_area_card": true,
      "show_score_preview": true,
      "show_ai_entry": true,
      "illustrative": true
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
          "show_example": true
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
          "show_example": true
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
          "show_example": true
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
export default devHome
