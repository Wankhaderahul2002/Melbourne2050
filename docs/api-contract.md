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

- Continue replacing temporary data paths with Rui's final DS/AI implementation
  where needed.
- Replace the temporary CSV-backed area repository with the final MySQL/database
  area data source.
