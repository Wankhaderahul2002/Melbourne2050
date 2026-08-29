# Liveability API Contract

This document describes the first mock version of the liveability API. The
frontend can use this contract while Rui's real DS/AI scoring implementation is
pending.

## Temporary assumptions

- The supported factors are `population`, `housing`, and `climate`.
- Each weight must be an integer from `1` to `5`.
- The default weight for each factor is `3`.
- Supported years are temporarily `[2026, 2030, 2035, 2040, 2045, 2050]`.
- All current area factor scores are mock values of `50`.
- The calculation is a normalised weighted average.
- Because all factor scores are currently `50`, changing valid weights does not
  change the mock `liveability_score`; it remains `50.0`.
- No Redis, PostgreSQL models, migrations, external open-data calls, user
  profiles, authentication, or GeoJSON are included in this mock version.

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
    "supported_years": [2026, 2030, 2035, 2040, 2045, 2050],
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
    "mock_notice": "Liveability data and calculation are mock values while the DS/AI implementation is pending."
  }
}
```

## Calculate

Purpose: return mock liveability results for several Melbourne areas using the
requested year and weights.

Method and URL: `POST /api/v1/liveability/calculate/`

Request requirements:

- The request body must be a JSON object.
- `year` is required and must be an integer.
- `year` must be one of `[2026, 2030, 2035, 2040, 2045, 2050]`.
- `weights` is required and must be an object.
- `weights.population`, `weights.housing`, and `weights.climate` are required.
- Weight values must be integers from `1` to `5`.
- Boolean values are rejected, even though Python treats booleans as integer-like.
- Unexpected factor keys are rejected.

Sample request:

```json
{
  "year": 2035,
  "weights": {
    "population": 3,
    "housing": 4,
    "climate": 2
  }
}
```

Success response: `200 OK`

```json
{
  "success": true,
  "data": {
    "year": 2035,
    "weights": {
      "population": 3,
      "housing": 4,
      "climate": 2
    },
    "is_mock": true,
    "areas": [
      {
        "area_id": 1,
        "asgs_code": "MOCK001",
        "name": "Northcote",
        "year": 2035,
        "factor_scores": {
          "population": 50,
          "housing": 50,
          "climate": 50
        },
        "weights": {
          "population": 3,
          "housing": 4,
          "climate": 2
        },
        "liveability_score": 50.0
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

- Replace the mock area data with Rui's DS/AI area scores.
- Replace the dummy normalised weighted-average calculation with Rui's real
  DS/AI calculation function.
