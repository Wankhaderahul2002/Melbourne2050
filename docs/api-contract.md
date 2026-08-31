# Liveability API Contract

This document describes the first mock version of the liveability API. The
frontend can use this contract while Rui's real DS/AI scoring implementation is
pending.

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

## Confirmed Years

- Current year is `2026`.
- Projection years are `2027`, `2032`, `2037`, `2042`, `2047`, and `2052`.
- Supported years are `[2026, 2027, 2032, 2037, 2042, 2047, 2052]`.

## Areas GeoJSON

Purpose: provide mock area boundary data required by the frontend Mapbox map.

HTTP method: `GET`

Endpoint: `/api/v1/liveability/areas/`

Request body: none.

The current response contains mock GeoJSON data. Coordinates use GeoJSON order:
`[longitude, latitude]`.

Success response: `200 OK`

```json
{
  "success": true,
  "data": {
    "type": "FeatureCollection",
    "features": [
      {
        "type": "Feature",
        "id": 1,
        "properties": {
          "area_id": 1,
          "asgs_code": "206041122",
          "name": "Northcote"
        },
        "geometry": {
          "type": "Polygon",
          "coordinates": [
            [
              [144.98, -37.77],
              [144.99, -37.77],
              [144.99, -37.78],
              [144.98, -37.78],
              [144.98, -37.77]
            ]
          ]
        }
      },
      {
        "type": "Feature",
        "id": 2,
        "properties": {
          "area_id": 2,
          "asgs_code": "206041123",
          "name": "Brunswick"
        },
        "geometry": {
          "type": "Polygon",
          "coordinates": [
            [
              [144.95, -37.76],
              [144.96, -37.76],
              [144.96, -37.77],
              [144.95, -37.77],
              [144.95, -37.76]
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
- All current area factor scores are mock values of `50`.
- The calculation is a normalised weighted average.
- Because all factor scores are currently `50`, changing valid weights does not
  change the mock `liveability_score`; it remains `50.0`.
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
- `year` must be one of `[2026, 2027, 2032, 2037, 2042, 2047, 2052]`.
- `weights` is required and must be an object.
- `weights.population`, `weights.housing`, and `weights.climate` are required.
- Weight values must be integers from `1` to `5`.
- Boolean values are rejected, even though Python treats booleans as integer-like.
- Unexpected factor keys are rejected.

Sample request:

```json
{
  "year": 2037,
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
    "year": 2037,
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
        "year": 2037,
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
- Replace the mock area boundaries and metadata with records aligned to the
  final DS/database area data.
