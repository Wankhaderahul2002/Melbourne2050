# Liveability API Contract

This document describes the current mock version of the liveability API. The
frontend can use this contract while Rui's real DS/AI scoring implementation and
the database-backed area repository are pending.

## Homepage API

Purpose: provide read-only homepage content for the frontend.

HTTP method: `GET`

Endpoint: `/api/v1/home/`

Request body: none.

Success response: `200 OK`

```json
{
  "success": true,
  "data": {
    "project_name": "Melbourne Liveability",
    "data_label": "OPEN DATA",
    "start_year": 2026,
    "end_year": 2052,
    "hero": {
      "title": "Find the Melbourne area that fits your life.",
      "description": "This platform helps people explore suitable places to live across Greater Melbourne using population, housing and climate information."
    },
    "dimensions": [
      {
        "key": "population",
        "label": "Population & growth"
      },
      {
        "key": "housing",
        "label": "Housing"
      },
      {
        "key": "climate",
        "label": "Climate & environment"
      }
    ],
    "tutorial": {
      "title": "Three steps to your result",
      "media_url": "",
      "steps": [
        "Adjust requirements",
        "Choose a year",
        "Select an area"
      ]
    },
    "discovery_cards": [
      {
        "order": 1,
        "title": "Find areas that fit you",
        "description": "Set your requirements to explore Melbourne areas that match your priorities."
      },
      {
        "order": 2,
        "title": "Understand each area",
        "description": "Compare population, housing and climate conditions across Melbourne."
      },
      {
        "order": 3,
        "title": "Look ahead to 2050",
        "description": "Explore how Melbourne’s liveability conditions are projected to change toward 2050."
      }
    ]
  }
}
```

`tutorial.media_url` is currently an empty placeholder. It will later contain the
hosted loop-video URL.

## Iteration 2 Homepage API

Purpose: provide static Iteration 2 homepage content for the frontend.

HTTP method: `GET`

Endpoint: `/api/v2/home/`

Request body: none.

Success response: `200 OK`

```json
{
  "success": true,
  "data": {
    "project_name": "Melbourne Liveability",
    "hero": {
      "eyebrow": "MELBOURNE LIVEABILITY",
      "title": "Explore Melbourne through",
      "highlighted_title": "what matters to you.",
      "description": "Compare liveability across Greater Melbourne using six connected factors. Explore current conditions from 2026 and projected possibilities through 2052—then shape the view around your own priorities.",
      "primary_cta": {
        "label": "Explore Melbourne Today",
        "route": "/today"
      },
      "secondary_cta": {
        "label": "Explore Future Melbourne",
        "route": "/projection"
      }
    },
    "factors": [
      {
        "key": "population",
        "label": "Population",
        "short_description": "People & growth",
        "description": "Population conditions, growth and population pressure.",
        "order": 1
      },
      {
        "key": "housing",
        "label": "Housing",
        "short_description": "Housing conditions",
        "description": "Housing conditions, availability and the overall housing environment.",
        "order": 2
      },
      {
        "key": "climate",
        "label": "Climate",
        "short_description": "Climate & environment",
        "description": "Climate and environmental conditions and related environmental pressure.",
        "order": 3
      },
      {
        "key": "healthcare",
        "label": "Healthcare",
        "short_description": "Services & access",
        "description": "Access to and coverage of healthcare services, clinics or hospitals.",
        "order": 4
      },
      {
        "key": "schools",
        "label": "Schools",
        "short_description": "Education access",
        "description": "School density and accessibility to education facilities.",
        "order": 5
      },
      {
        "key": "green_space",
        "label": "Green Space",
        "short_description": "Parks & open space",
        "description": "The amount or accessibility of parks, open spaces and green areas.",
        "order": 6
      }
    ],
    "why_liveability": {
      "eyebrow": "WHY LIVEABILITY MATTERS",
      "title": "Melbourne is changing.",
      "highlighted_title": "Different areas experience it differently.",
      "description": "Population growth, housing conditions, climate pressure, access to healthcare and schools, and green space do not affect every part of Melbourne in the same way. This platform helps you explore which areas better align with the way you want to live.",
      "closing_message": "Liveability is not only about the data. What matters most depends on you."
    },
    "priorities_demo": {
      "eyebrow": "YOUR PRIORITIES",
      "title": "Liveability means something different to everyone.",
      "description": "Two people can look at the same suburb and value it differently. Factor data remains fixed; your 1–5 priorities change how strongly each selected factor contributes to the overall score.",
      "tutorial": {
        "eyebrow": "INTERACTIVE TUTORIAL",
        "title": "Adjust what matters to you.",
        "instruction": "Move a priority slider and see how your Liveability Score responds.",
        "min_priority": 1,
        "max_priority": 5,
        "default_priority": 3,
        "demo_interval_ms": 3000
      },
      "example_factor_scores": {
        "population": 72,
        "housing": 61,
        "climate": 84,
        "healthcare": 68,
        "schools": 75,
        "green_space": 70
      },
      "default_priorities": {
        "population": 3,
        "housing": 3,
        "climate": 3,
        "healthcare": 3,
        "schools": 3,
        "green_space": 3
      },
      "result": {
        "title": "Your Liveability Score.",
        "explanation_title": "Same suburb. Same underlying factor data.",
        "explanation": "Different priorities can produce a different overall score. A high priority does not change a suburb's underlying performance.",
        "cta": {
          "label": "Explore Melbourne Today",
          "route": "/today"
        }
      }
    },
    "how_it_works": {
      "eyebrow": "HOW IT WORKS",
      "title": "From your priorities to your view of Melbourne.",
      "description": "You do not need to understand the data or scoring before you begin. The experience is designed around three simple steps.",
      "steps": [
        {
          "order": 1,
          "title": "Set priorities",
          "description": "Choose how important each of the six liveability factors is to you."
        },
        {
          "order": 2,
          "title": "Explore Melbourne",
          "description": "Search, pan, zoom, select an area or review the Top 5 ranking."
        },
        {
          "order": 3,
          "title": "Understand results",
          "description": "Compare underlying factor scores with your personalised overall score."
        }
      ]
    },
    "timeline": {
      "eyebrow": "TODAY + FUTURE",
      "title": "Explore Melbourne across time.",
      "description": "Start with current 2026 conditions, then explore projected changes. Future results are projections—not guaranteed outcomes.",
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
      "animation_interval_ms": 1200,
      "actions": [
        {
          "order": 1,
          "eyebrow": "MELBOURNE TODAY",
          "label": "Explore current conditions",
          "route": "/today"
        },
        {
          "order": 2,
          "eyebrow": "FUTURE MELBOURNE",
          "label": "Explore projected change",
          "route": "/projection"
        }
      ]
    },
    "transparency": {
      "eyebrow": "DESIGNED FOR EXPLORATION",
      "title": "Understand the result.",
      "highlighted_title": "Not just the score.",
      "description": "Melbourne Liveability is designed to help you compare areas and explore possibilities—not to tell you where you should live.",
      "principles": [
        {
          "order": 1,
          "title": "Data transparency",
          "description": "Existing conditions are based on data used to compare Greater Melbourne areas."
        },
        {
          "order": 2,
          "title": "Transparent scoring",
          "description": "Six factor scores and your priorities remain visible."
        },
        {
          "order": 3,
          "title": "Your priorities",
          "description": "The overall score responds to how important each factor is to you."
        },
        {
          "order": 4,
          "title": "Missing data stays visible",
          "description": "No Data is shown as unavailable, never as a misleading zero."
        }
      ]
    },
    "final_cta": {
      "eyebrow": "READY TO EXPLORE?",
      "title": "What does liveability",
      "highlighted_title": "look like for you?",
      "description": "Set your priorities and explore Greater Melbourne from 2026 to 2052.",
      "primary_cta": {
        "label": "Explore Melbourne Today",
        "route": "/today"
      },
      "secondary_cta": {
        "label": "Explore Future Melbourne",
        "route": "/projection"
      }
    }
  }
}
```

Unsupported methods, including `POST`, return the project's standard DRF error
wrapper with `success: false` and `error.status: 405`.

Static content note: this endpoint returns static Iteration 2 homepage content
from the backend. It does not perform live scoring, area lookup, authentication,
or external data fetches.

Contract note: the Iteration 2 homepage factor keys are `population`, `housing`,
`climate`, `healthcare`, `schools`, and `green_space`. The v1 calculate/config
APIs currently support only `population`, `housing`, and `climate`; the team
should decide whether the additional homepage factors will become scoring
factors later or remain presentation-only content.

## Iteration 2 Liveability Config API

Purpose: provide frontend configuration for Iteration 2 liveability maps,
factor priorities, score categories, and recommended-area sorting.

Method and URL: `GET /api/v2/liveability/config/`

Request body: none.

Success response: `200 OK`

```json
{
  "success": true,
  "data": {
    "current_year": 2026,
    "supported_years": [2026, 2027, 2032, 2037, 2042, 2047, 2052],
    "projection_years": [2027, 2032, 2037, 2042, 2047, 2052],
    "factors": [
      {
        "key": "population",
        "label": "Population",
        "description": "Population conditions, growth and population pressure.",
        "default_selected": true,
        "priority": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      },
      {
        "key": "housing",
        "label": "Housing",
        "description": "Housing conditions, availability and the overall housing environment.",
        "default_selected": true,
        "priority": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      },
      {
        "key": "climate",
        "label": "Climate",
        "description": "Climate resilience and environmental conditions.",
        "default_selected": true,
        "priority": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      },
      {
        "key": "healthcare",
        "label": "Healthcare",
        "description": "Access to healthcare services and facilities.",
        "default_selected": true,
        "priority": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      },
      {
        "key": "schools",
        "label": "Schools",
        "description": "Accessibility to education facilities.",
        "default_selected": true,
        "priority": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      },
      {
        "key": "green_space",
        "label": "Green Space",
        "description": "Access to parks, open spaces and green areas.",
        "default_selected": true,
        "priority": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      }
    ],
    "priority_labels": {
      "1": "Very low",
      "2": "Low",
      "3": "Moderate",
      "4": "High",
      "5": "Very high"
    },
    "scoring": {
      "method": "weighted_average_selected_factors",
      "rounding": "nearest_integer",
      "min_score": 0,
      "max_score": 100,
      "categories": [
        {"key": "low", "label": "Low", "min": 0, "max": 45},
        {"key": "medium", "label": "Medium", "min": 46, "max": 75},
        {"key": "high", "label": "High", "min": 76, "max": 100}
      ],
      "missing_data_label": "No Data"
    },
    "recommendation": {
      "label": "Recommended",
      "top_n": 5,
      "primary_sort": {
        "field": "liveability_score",
        "direction": "desc"
      },
      "tie_breaker": {
        "field": "km_from_cbd",
        "direction": "asc"
      }
    }
  }
}
```

Server-error response: `500 Internal Server Error`

```json
{
  "success": false,
  "error": {
    "status": 500,
    "message": "Unable to load liveability configuration."
  }
}
```

## Iteration 2 Liveability Areas API

Purpose: provide the same GeoJSON area feature collection as the v1 areas
endpoint.

Method and URL: `GET /api/v2/liveability/areas/`

Request body: none.

Success response: `200 OK`

The response body is identical to `GET /api/v1/liveability/areas/` and reuses
the same CSV-backed GeoJSON feature collection logic.

Server-error response: `500 Internal Server Error`

```json
{
  "success": false,
  "error": {
    "status": 500,
    "message": "Unable to load Greater Melbourne area data."
  }
}
```

## Iteration 2 Liveability Scores API

Purpose: return database-backed factor-score data for the seven supported
Iteration 2 years. This read-only endpoint replaces the misleading v1
`/calculate/` naming for clients that only need underlying factor scores.

Method and URL: `GET /api/v2/liveability/scores/`

Request body: none.

Success response: `200 OK`

The response includes only supported years `[2026, 2027, 2032, 2037, 2042,
2047, 2052]`. `data_type` is `current` for 2026 and `projection` for every later
supported year. Areas are returned in the same deterministic order as the area
CSV. Each area contains only `sa2_code`, `name`, and `factor_scores`.

Missing individual factor scores are returned as `null`, never `0`. If an area
has no rows for a supported year, the area remains in the response with all six
factor keys set to `null`. The endpoint does not accept weights and does not
return a personalised or overall liveability score.

```json
{
  "success": true,
  "data": {
    "years": [
      {
        "year": 2026,
        "data_type": "current",
        "areas": [
          {
            "sa2_code": "206011106",
            "name": "Brunswick East",
            "factor_scores": {
              "population": 48.0,
              "housing": 64.24,
              "climate": 81.06,
              "healthcare": null,
              "schools": null,
              "green_space": null
            }
          }
        ]
      }
    ]
  }
}
```

Server-error response: `500 Internal Server Error`

```json
{
  "success": false,
  "error": {
    "status": 500,
    "message": "Unable to load liveability score data."
  }
}
```

## Iteration 2 Liveability Info API

Purpose: provide static map-guide and factor-help content for the Iteration 2
frontend.

Method and URL: `GET /api/v2/liveability/info/`

Request body: none.

Success response: `200 OK`

```json
{
  "success": true,
  "data": {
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
          "Explore Greater Melbourne areas directly on the map or by using search.",
          "Use the Top 5 Recommended Areas to identify areas that best match your selected factors and priorities."
        ]
      },
      {
        "key": "factor_selection",
        "title": "Selecting Liveability Factors",
        "order": 2,
        "content": [
          "The six liveability factors are Population, Housing, Climate, Healthcare, Schools and Green Space.",
          "Only selected factors are included in your personalised Liveability Score.",
          "Deselecting a factor removes it from the calculation but does not change its underlying area data."
        ]
      }
    ],
    "factors": [
      {
        "key": "population",
        "label": "Population",
        "description": "Population conditions, growth and population pressure.",
        "higher_score_meaning": "A higher score indicates more favourable population-related liveability conditions."
      }
    ]
  }
}
```

The example above is abbreviated. The complete response includes all eight guide
sections from the supplied Iteration 2 API contract and all six factor guide
entries in factor-key order.

Server-error responses: `500 Internal Server Error`

```json
{
  "success": false,
  "error": {
    "status": 500,
    "message": "Unable to load liveability information."
  }
}
```

```json
{
  "success": false,
  "error": {
    "status": 500,
    "message": "Liveability information configuration is invalid."
  }
}
```

## Iteration 2 Error Envelope Note

The supplied Iteration 2 examples show unsupported methods with
`error.message: "Method not allowed."`. This project already has a global DRF
exception handler that wraps DRF-recognised errors, including `405 Method Not
Allowed`, as `success: false`, `error.status`, and `error.details`. The v2
liveability endpoints preserve that established envelope rather than changing
all API method-error behaviour.

## Confirmed Years

- Current year is `2026`.
- Projection years are `2027`, `2032`, `2037`, `2042`, `2047`, and `2052`.
- Supported years are `[2026, 2027, 2032, 2037, 2042, 2047, 2052]`.

## Areas GeoJSON

Purpose: provide temporary CSV-backed SA2 boundary data required by the frontend
Mapbox map.

HTTP method: `GET`

Endpoint: `/api/v1/liveability/areas/`

Request body: none.

The current response contains a GeoJSON `FeatureCollection` built from
`backend/core/data/suburb.csv`. The CSV is a temporary source and will later be
replaced by the database/DS implementation.

`sa2_code` is the canonical geographic join key. Use it to match GeoJSON
features from this endpoint with area results from `POST
/api/v1/liveability/calculate/`. `area_id` is a deterministic temporary integer
generated from CSV row order for backward compatibility only. `asgs_code` is
also retained for backward compatibility and currently contains the same value as
`sa2_code`.

Coordinates use GeoJSON order: `[longitude, latitude]`. The example geometry
coordinates below are abbreviated for readability; actual responses include the
full parsed CSV geometry. Geometries may be either `Polygon` or `MultiPolygon`.

Success response: `200 OK`

```json
{
  "success": true,
  "data": {
    "type": "FeatureCollection",
    "features": [
      {
        "type": "Feature",
        "id": "206011106",
        "properties": {
          "area_id": 1,
          "asgs_code": "206011106",
          "sa2_code": "206011106",
          "name": "Brunswick East",
          "short_name": "Brunswick East",
          "region": "Inner",
          "centroid_lat": -37.768903,
          "centroid_lon": 144.977668,
          "area_sqkm": 2.1682,
          "km_from_cbd": 5.1
        },
        "geometry": {
          "type": "Polygon",
          "coordinates": [
            [
              [144.973, -37.758],
              [144.982, -37.758],
              [144.982, -37.776],
              [144.973, -37.776],
              [144.973, -37.758]
            ]
          ]
        }
      }
    ]
  }
}
```

## Temporary assumptions

- The supported factors are `population`, `housing`, and `climate`.
- Each weight must be an integer from `1` to `5`.
- The default weight for each factor is `3`.
- Area boundaries and metadata currently come from `backend/core/data/suburb.csv`.
- `sa2_code` is the canonical geographic join key between map features and
  calculation results.
- `asgs_code` is a backward-compatible alias for `sa2_code`.
- Area factor scores currently come from the configured database.
- Calculate returns one result set for every year from 2026 through 2052 in a
  single response.
- Liveability score calculations are currently performed by the frontend. The
  backend returns factor-score data only.
- No Redis, PostgreSQL models, migrations, external open-data calls, user
  profiles, authentication, or media-storage implementation are included in this
  mock version.

## Config

Purpose: provide frontend configuration for supported years, factors, and weight
bounds.

Method and URL: `GET /api/v1/liveability/config/`

Request body: none.

Success response: `200 OK`

```json
{
  "success": true,
  "data": {
    "current_year": 2026,
    "supported_years": [2026, 2027, 2032, 2037, 2042, 2047, 2052],
    "factors": [
      {
        "key": "population",
        "label": "Population",
        "description": "Mock population pressure and service-demand factor.",
        "weight": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      },
      {
        "key": "housing",
        "label": "Housing",
        "description": "Mock housing availability and affordability factor.",
        "weight": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      },
      {
        "key": "climate",
        "label": "Climate",
        "description": "Mock climate resilience and exposure factor.",
        "weight": {
          "min": 1,
          "max": 5,
          "default": 3
        }
      }
    ],
    "is_mock": true,
    "mock_notice": "Some liveability responses still include temporary or mock values while the DS/AI implementation is pending."
  }
}
```

## Calculate

Purpose: return real area factor-score data for all CSV-backed SA2 areas across
every year from 2026 through 2052.

Method and URL: `POST /api/v1/liveability/calculate/`

Request requirements:

- The request body must be a JSON object.
- `weights` is required and must be an object.
- `weights.population`, `weights.housing`, and `weights.climate` are required.
- Weight values must be integers from `1` to `5`.
- Boolean values are rejected, even though Python treats booleans as integer-like.
- Unexpected factor keys are rejected.
- `weights` is retained for request compatibility and validation. It is not used
  in the backend factor-score response because liveability scores are currently
  calculated by the frontend.
- The response includes results for every year from 2026 through 2052 inclusive.
- Individual factor scores may be `null` when that metric is unavailable in the
  source database.

Sample request:

```json
{
  "weights": {
    "population": 3,
    "housing": 4,
    "climate": 2
  }
}
```

Success response: `200 OK`

The example below is abbreviated for readability. Actual responses include every
year from 2026 through 2052, and each year includes the full CSV-backed area
list.

```json
{
  "success": true,
  "data": {
    "is_mock": false,
    "years": [
      {
        "year": 2026,
        "areas": [
          {
            "area_id": 1,
            "asgs_code": "206011106",
            "sa2_code": "206011106",
            "name": "Brunswick East",
            "factor_scores": {
              "population": 48.0,
              "housing": 64.24,
              "climate": 81.06
            }
          }
        ]
      }
    ]
  }
}
```

Validation-error response: `400 Bad Request`

```json
{
  "success": false,
  "error": {
    "status": 400,
    "details": {
      "weights": {
        "climate": [
          "This field is required."
        ]
      }
    }
  }
}
```

## TODOs

### AI assistant database query layer (iteration 3)

For POST `/api/ai/chat/`, cookie/session behavior, action schemas, error responses
and frontend handoff, see [AI chat API contract](ai-chat-api.md).

The assistant's Python tools use `ai_assistant.repository.Repository` and
`ai_assistant.data_service.DataService`. This is a local function contract, not a
new HTTP endpoint. The source is the October 5, 2026 **Melbourne 2050 — database
reference**, together with its ER diagram.

The `repository.execute_read(sql, parameters)` adapter uses Django's configured
connection and bound query parameters, returning dictionaries keyed by cursor
column names. Authorised execution no longer requires `AI_ASSISTANT_DB_ENABLED`.
Only single SELECT, SHOW, DESCRIBE or DESC statements are accepted; write statements,
comments, semicolons, INTO and FOR UPDATE are rejected. SQL templates are owned by
the repository, with user values bound separately. Connection failures raise
sanitised errors, never substitute empty results.

`get_area_scores` now reads the verified `v_suburb_positions` view, with
`timeline_year` used for year validation. The reusable
`ai_assistant.data_service.resolve_area(area)` matches in this order: exact SA2
code, exact canonical name, exact short name, partial canonical name, partial
short name. Names are case-insensitive and trimmed; partial queries bind literal
substrings using INSTR, so percent/underscore characters are not SQL wildcards.
The first non-empty priority wins, but multiple SA2s at that priority are never
automatically narrowed. Results are `resolved` (canonical `area`, `sa2_code`,
`suburb_id`), `ambiguous` (`query`, `matches`, clarification `message`), or
`not_found` (`query`, empty `matches`, helpful `message`).

Data tools and `select_area` share this resolution logic. Existing DataService
tools reuse their loaded suburb metadata; view-based scores and selection use
the verified view identities. Python data functions raise `AreaResolutionError`
for unresolved identities, with the structured outcome in `.result`. The
dispatcher converts that exception into a normal tool result. Real database
failures remain separate. The fact query binds the resolved SA2 code and year;
duplicate rows fail instead of selecting an arbitrary record. Selection actions
contain the canonical name and code; conflicting supplied identifiers fail.

The chat service sends ambiguity to Gemini with `is_error=false`, stops further
tool execution in that turn, and returns the resolver's clarification question.
It retains the candidates in session state until the user names one canonical
area or supplies its SA2 code. A vague "yes" repeats the question. The selected
code replaces the original ambiguous name in subsequent tool arguments for the
pending request. `reset_context=true` starts a new conversation instead.

Offline resolver, conversation and executor checks from `backend`:

```bash
python -m unittest ai_assistant.test_function_framework ai_assistant.test_chat.ChatServiceTests ai_assistant.test_chat.DjangoExecutorTests -v
```

Read-only resolution and tool-result checks on EC2 from `backend`:

```bash
python manage.py shell -c "import json; from ai_assistant.data_service import resolve_area; print(json.dumps(resolve_area('Clayton'), indent=2))"
python manage.py shell -c "import json; from ai_assistant.dispatcher import execute_function; print(json.dumps(execute_function('get_area_scores', {'area': 'Clayton', 'year': 2042}), indent=2))"
```

Run its read-only live test from `backend` on EC2 with the environment activated:

```bash
python -m ai_assistant.test_get_area_scores_rds --run-on-ec2
```

The test selects a real SA2 with a 2042 view row and verifies the transformed
response against that row. It is not run locally.

Other query plans read documented columns in `timeline_year`, `suburb`, `region`,
`factor`, `factor_option`, `position_method`, `suburb_position`, `preference_set`
and `preference_weight`. The reference names views but does not specify their
columns or definitions, so the repository uses explicit joins against documented
base tables. It does not guess view fields or join iteration 2 saved results into
iteration 3 observations. No assistant query writes data or runs migrations.

Response semantics:

- `get_area_scores` returns canonical identity, location, year, `overall_score: null`,
  seven factors with nullable `position`, and `data_quality` preserving
  `factors_available`, `factors_missing`, `any_extrapolated` and `any_estimated`.
  Housing alone has `raw_value` from `housing_rent`. No other indicators or
  explanation metadata are invented. `value_semantics` is `neutral_position`.
- Zero is a valid position; nulls remain null. Other tools using base-table profiles
  preserve a stored `insufficient_data` status.
  A completely absent row is distinguished as `not_recorded` with null values.
  Inconsistent availability/position values and duplicate fact rows raise
  `DataIntegrityError`; there is no MAX aggregation to hide inconsistent facts.
- Healthcare and environment distances are displayed as absolute values. The
  stored negated value and the database unit remain available for provenance.
- `compare_areas`, `get_area_timeseries` and `search_areas` operate on neutral
  positions. Search thresholds are inclusive 0–100 position bounds, not native
  rent budgets. Every selected or constrained factor must be available to match.
- `get_top_areas(factor=...)` orders **highest axis positions**, explicitly not
  best places to live. Ties use SA2 code only for stable display order.
  `get_change_rankings` supports explicit `increase`/`decrease` directions for
  signed position differences, excluding areas missing either endpoint. Changes
  in per-year percentile rank must not be described as native-unit improvements.
- Overall rankings, `improvement`/`decline` claims, recommendations and similarity
  rankings return `status="methodology_unavailable"` with a reason and no invented
  ranking. Recommendation and similarity candidate validation/eligibility is
  implemented. Completing numerical ranking additionally requires the approved
  preference-match/aggregation and similarity formulas; weights alone do not
  specify `closest` targets or `at_most` budgets. The reference does not supply
  these formulas. Existing iteration 2 weighted averages are not reused.
- Input weights remain relative non-negative priorities; they are not inserted
  into `preference_weight`. Stored default weights exposed as metadata retain
  the documented 1–5 scale. Authored defaults are not silently applied to a user.
- Metadata sections are `available_years`, `available_factors`, `geographic_scope`,
  `areas`, `data_availability` and `preference_config`. Passing no section returns
  all. Actual years and areas come from rows, not fixed counts. `climate` remains
  visible as active metadata without options; default profiles use active factors
  that have configured options. `schools` is an assistant alias for `education`.
- Bad inputs/unknown or ambiguous areas raise `ValueError`. Adapter failures are
  sanitised as `DataAccessError`, rather than exposing SQL, endpoints or credentials.
  Database data that violates the contract raises `DataIntegrityError`.
- UI actions remain structured requests for the frontend. `get_ui_state` reads
  the chat request's frontend-reported snapshot and session context; no UI state
  table or confirmed frontend execution is assumed.

Offline validation from the repository root:

```powershell
py -3.13 -m unittest discover -s backend/ai_assistant -p test_function_framework.py -v
```

The tests use synthetic fixtures and an in-memory SQLite executor for the shared
SELECT syntax, adapting `%s` placeholders only inside the test executor. They do
not connect to RDS or call Gemini. These checks verify query relationships and
transformations, not the deployed MySQL schema or live permissions.

### Existing backend work

- Continue replacing temporary data paths with Rui's final DS/AI implementation
  where needed.
- Replace the temporary CSV-backed area repository with the final MySQL/database
  area data source.
