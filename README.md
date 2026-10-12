# Melbourne 2050

Melbourne 2050 is a liveability decision-support application that helps young adults explore Greater Melbourne areas based on their personal preferences, current conditions, and future projections. It combines an interactive map, configurable liveability factors, ranked recommendations, and area comparison to make location trade-offs easier to understand.

This repository is an academic project for Monash University FIT5120 — Industry Experience Studio Project, developed by FIT5120 S2 Team TP36.

## Table of Contents

- [Project Overview](#project-overview)
- [Iteration 3 Overview](#iteration-3-overview)
- [Iteration 3 Factors](#iteration-3-factors)
- [Personalisation Flow](#personalisation-flow)
- [System Architecture](#system-architecture)
- [Backend API](#backend-api)
- [Positions API](#positions-api)
- [Preference Configuration](#preference-configuration)
- [Supported Years](#supported-years)
- [Geography and Areas](#geography-and-areas)
- [About and Map Guide APIs](#about-and-map-guide-apis)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Testing and Code Quality](#testing-and-code-quality)
- [Deployment](#deployment)
- [Security and Configuration](#security-and-configuration)

## Project Overview

Melbourne 2050 supports people who want to:

- identify areas that fit their priorities;
- understand present-day population, housing, environmental, service, and transport conditions;
- explore how those conditions may change in supported projection years;
- apply optional limits such as maximum rent or distance from services;
- review a personalised Top 5; and
- compare two areas using the same preferences and year.

The primary audience is young adults aged 18–30 considering future housing, study, work, and lifestyle options in Greater Melbourne. The application is a decision-support tool, not a claim that one area is universally best.

## Iteration 3 Overview

Iteration 3 changes the liveability contract from backend-returned factor scores to **neutral factor positions and real-world values**.

The Django backend provides:

- neutral factor positions;
- real-world measurements;
- availability, quality, and extrapolation metadata;
- preference and hard-filter configuration; and
- GeoJSON area data.

The frontend owns personalisation. It applies the user's factor preferences, importance weighting, and optional hard filters; calculates each personalised liveability result; ranks eligible areas; produces the Top 5 recommendations; and supports comparison between areas.

The backend does **not** calculate a universal personalised score or final ranking. A neutral position describes an area's location on a factor scale before the user's preferences are applied.

## Iteration 3 Factors

The factor order is part of the API contract.

| Order | Key | Label | Real-world measure |
| ---: | --- | --- | --- |
| 1 | `population` | Population | Population density |
| 2 | `housing` | Housing | Median weekly rent |
| 3 | `environment` | Environment | Distance to the nearest beach |
| 4 | `green_space` | Green Space | Green-space hectares per 1,000 residents |
| 5 | `education` | Education | Schools per 10,000 residents |
| 6 | `healthcare` | Healthcare | Distance to the nearest hospital |
| 7 | `transport` | Transport | Weighted public-transport departures per square kilometre per week |

## Personalisation Flow

Iteration 3 keeps the final calculation in the frontend:

```text
User preferences
  → optional hard filters
  → factor preference matching
  → importance weighting
  → personalised liveability result
  → ranking
  → Top 5
  → compare areas
```

Preference matching converts each neutral factor position into a user-specific match. Importance values control how strongly selected factors contribute. Hard filters can exclude areas before ranking; the v3 configuration currently defines maximum weekly rent, hospital distance, beach distance, and distance from the Melbourne CBD. Missing required data is not treated as zero.

## System Architecture

```mermaid
flowchart LR
    U[User] --> F[Vue 3 frontend]
    F -->|v3 JSON APIs| A[Django REST API]
    A -->|SQL views| D[(AWS RDS MySQL)]
    A -. deployed by GitHub Actions .-> E[AWS EC2]
```

The Vue frontend handles interaction, preference matching, filtering, personalised calculation, ranking, Top 5 recommendations, and comparison. Django REST Framework exposes configuration, geography, position data, and structured content. The backend reads Iteration 3 liveability and preference data from MySQL views in AWS RDS.

The repository also contains an Azure Static Web Apps SPA fallback configuration for the frontend. The only checked-in deployment workflow currently deploys the Django backend to AWS EC2; no current frontend deployment workflow is present in this branch.

## Backend API

The local API base URL is `http://127.0.0.1:8000/api`.

### Iteration 3 endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/v3/liveability/config/` | Returns supported years, ordered factor definitions, preference controls, importance labels, hard filters, result bands, and recommendation rules. |
| `GET` | `/api/v3/liveability/areas/` | Returns Greater Melbourne area boundaries and metadata as a GeoJSON `FeatureCollection`. |
| `GET` | `/api/v3/liveability/positions/` | Returns neutral factor positions, real-world values, and data-quality metadata for every supported year and area. This replaces the old v3 score-style route. |
| `GET` | `/api/v3/liveability/info/` | Returns structured Map Guide content used by the frontend. |
| `GET` | `/api/v3/about/` | Returns structured About-page project content. |

`/api/v3/liveability/scores/` is **not** a registered Iteration 3 endpoint.

### Backward-compatible endpoints

The existing Iteration 2 routes remain registered for clients that still use the earlier contract:

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/v2/home/` | Iteration 2 home-page content. |
| `GET` | `/api/v2/liveability/config/` | Iteration 2 factor and year configuration. |
| `GET` | `/api/v2/liveability/areas/` | GeoJSON area data. |
| `GET` | `/api/v2/liveability/scores/` | Iteration 2 backend factor-score payload. |
| `GET` | `/api/v2/liveability/info/` | Iteration 2 Map Guide content. |

The repository also retains v1 foundation routes. New Iteration 3 integrations should use the v3 endpoints above.

### Utility and content endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/health/` | Returns backend service health. |
| `GET` | `/api/team/` | Returns active `TeamMember` records from the Django ORM. |
| `GET` | `/api/v3/home/` | Returns the current v3 home route's structured content. |

Successful application responses generally use a `success` and `data` envelope. Handled failures use a `success: false` response with an `error` object, and unexpected failures return a generic message without exposing internal exception details.

## Positions API

The positions service reads from the AWS RDS database view `v_position_detail`. Results are grouped by supported year and area. Each factor result can contain:

| Field | Meaning |
| --- | --- |
| `position` | Neutral factor position on a 0–100 scale. It is not a personalised score. |
| `value` | Real-world measurement in the factor's configured unit. |
| `availability` | Data availability status, such as `available` or `insufficient_data`. |
| `quality_flag` | Quality metadata such as `estimated`, when supplied by the data view. |
| `is_extrapolated` | Boolean indicating whether the value is extrapolated. |

Important normalisation rules are enforced by the service:

- if either `position` or `value` is missing, the API returns both as `null` and reports `insufficient_data` when no more specific unavailable status is supplied;
- numeric zero is valid data and is preserved;
- environment and healthcare distance `value` fields are returned as positive kilometres; and
- converting a distance value to positive kilometres does not change its neutral `position`.

Each area result also includes `factors_available`, `any_estimated`, and `any_extrapolated` summary metadata. Unsupported intermediate database years are filtered out of the API response.

## Preference Configuration

Iteration 3 preference options are loaded from the RDS view `v_preference_config`. Database-backed options include:

- an option key and display label;
- display ordering; and
- a target neutral position where applicable.

The config service merges those options into the fixed seven-factor contract without changing factor order. Population uses configured low, medium, and high targets, while Housing accepts a preferred maximum weekly-rent value. Environment, Green Space, Education, Healthcare, and Transport receive their ordered options from `v_preference_config`.

## Supported Years

The API supports exactly these years:

| Year | Data type |
| ---: | --- |
| 2026 | Current |
| 2027 | Projection |
| 2032 | Projection |
| 2037 | Projection |
| 2042 | Projection |
| 2047 | Projection |
| 2052 | Projection |

Intermediate years that may exist in RDS are not exposed as API-supported years.

## Geography and Areas

`GET /api/v3/liveability/areas/` returns a GeoJSON `FeatureCollection` built from the repository's area dataset. Each feature includes Polygon or MultiPolygon geometry plus metadata such as the area name, region, centroid, area, and distance from the Melbourne CBD.

`sa2_code` is the canonical join key between GeoJSON geography and liveability position data. The legacy `asgs_code` property is retained as an alias. The `km_from_cbd` property is area metadata used by frontend filtering and as the configured tie-breaker when personalised results are equal.

## About and Map Guide APIs

### About API

`GET /api/v3/about/` provides structured project content, including:

- project purpose and intended audience;
- team information;
- data sources and limitations;
- methodology notes and processing stages;
- explanations of personalised results;
- the project's Sustainable Development Goal context; and
- a disclaimer.

### Map Guide / Info API

`GET /api/v3/liveability/info/` provides the frontend Map Guide content, including:

- getting-started steps;
- guidance for reading the map;
- an explanation of personalised matching;
- a future-projection explanation; and
- descriptions of all seven factors.

## Technology Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| Frontend | Vue 3, Vue Router, Pinia | Single-page interface and client-side state |
| Mapping | Mapbox GL JS | Interactive Greater Melbourne map |
| Frontend build and tests | Vite, Vitest, Vue Test Utils | Development, production builds, and unit tests |
| Backend | Django, Django REST Framework | JSON API and structured content |
| Database | AWS RDS MySQL | Liveability positions, preference configuration, and application data |
| Backend server | Gunicorn, WhiteNoise | WSGI serving and static-file support |
| Backend deployment | GitHub Actions, AWS EC2 | Automated backend copy, validation, migration, and service restart |

## Repository Structure

```text
melbourne-2050/
├── .github/workflows/
│   └── deploy-backend-ec2.yml
├── backend/
│   ├── config/
│   ├── core/
│   │   ├── data/
│   │   ├── migrations/
│   │   ├── about_v3_content.py
│   │   ├── liveability_v3_content.py
│   │   ├── liveability_v3_service.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── .env.example
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── utils/
│   │   └── views/
│   ├── .env.example
│   └── package.json
└── README.md
```

## Getting Started

### Prerequisites

- Git
- Python 3.12
- Node.js `^22.18.0` or `>=24.12.0`
- npm
- access to a compatible MySQL database containing the required tables and Iteration 3 views
- a Mapbox public access token for the interactive map

### 1. Clone the repository

```bash
git clone https://github.com/FIT5120-S2-TP36/melbourne-2050.git
cd melbourne-2050
```

The GitHub account performing the clone must have access if the repository is private.

### 2. Set up the backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment.

macOS or Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies and create the local environment file:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, use `Copy-Item .env.example .env` instead of `cp`. Fill in the required Django and database settings in `backend/.env`; never commit real values.

Then run:

```bash
python manage.py migrate
python manage.py runserver
```

The backend is normally available at `http://127.0.0.1:8000/`.

### 3. Set up the frontend

In a second terminal:

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev
```

On Windows PowerShell, use `Copy-Item .env.example .env`. For Iteration 3, configure the API base URL, set `VITE_API_VERSION` to `v3`, and provide a Mapbox public access token. The frontend and backend run in separate terminals during local full-stack development.

## Environment Variables

Only variable names and purposes are documented here. Do not place real credentials or secrets in this README.

### Frontend

| Variable | Purpose |
| --- | --- |
| `VITE_API_BASE_URL` | Base URL for the Django API, excluding the version segment |
| `VITE_API_VERSION` | API version segment; use `v3` for the Iteration 3 contract |
| `VITE_MAPBOX_TOKEN` | Mapbox public access token used by the map |

### Backend

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django cryptographic secret |
| `DJANGO_DEBUG` | Enables or disables debug mode |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated permitted hostnames |
| `CORS_ALLOWED_ORIGINS` | Comma-separated permitted frontend origins |
| `DJANGO_LOG_LEVEL` | Application logging level |
| `DB_NAME` | MySQL database name |
| `DB_USER` | MySQL database user |
| `DB_PASSWORD` | MySQL database password |
| `DB_HOST` | MySQL database host |
| `DB_PORT` | MySQL database port |

## Testing and Code Quality

### Backend

The current `backend/core/tests.py` suite contains **121 tests**. A passing full run reports all 121 tests successful. The suite covers:

- API contracts and allowed methods;
- database adapters and parameterised view queries;
- exact supported years and factor ordering;
- missing factor and area-year data;
- preservation of valid numeric zero;
- positive distance normalisation without changing position;
- quality and extrapolation metadata;
- duplicate-row and data-source handling; and
- standard API error handling.

Run backend checks from `backend/` with the virtual environment active and a safe test database configuration:

```bash
python manage.py check
python manage.py test
```

### Frontend

Run frontend commands from `frontend/`:

| Command | Purpose |
| --- | --- |
| `npm run dev` | Start the Vite development server |
| `npm run build` | Create the production build |
| `npm run preview` | Preview the production build locally |
| `npm run test:unit -- --run` | Run the Vitest suite once |
| `npm run lint` | Run Oxlint and ESLint with automatic fixes |
| `npm run format` | Format frontend source files with Prettier |

## Deployment

The checked-in GitHub Actions workflow deploys backend changes from configured branches to AWS EC2. It copies `backend/`, creates or reuses a virtual environment, installs dependencies, runs Django system checks and migrations, restarts the `melbourne2050` systemd service, and verifies that the service is active.

Live application data is read from AWS RDS MySQL. EC2 host details, SSH keys, database credentials, and other deployment secrets are supplied outside the repository through protected configuration.

The frontend contains `staticwebapp.config.json` for SPA navigation on Azure Static Web Apps, but this branch does not contain a frontend deployment workflow. Do not infer a current public deployment URL from that configuration alone.

## Security and Configuration

- Never commit `.env` files, database passwords, API secrets, private keys, access tokens, or cloud credentials.
- Use a distinct `DJANGO_SECRET_KEY` in each environment.
- Set `DJANGO_DEBUG=False` in production.
- Restrict `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` to approved domains.
- Keep AWS, database, Mapbox, and deployment credentials in the appropriate secret store.
- Review logs before sharing them because request paths and operational information may be recorded.
- Apply database migrations and dependency updates through reviewed changes.

## Version History

| Version | Summary |
| --- | --- |
| Iteration 1 | Initial Vue and Django project foundation |
| Iteration 2 | Map exploration, factor-score APIs, frontend weighting, ranking, Top 5, and comparison foundation |
| Iteration 3 | Neutral position and real-world value APIs, database-backed preference configuration, seven-factor contract, metadata-rich missing-data handling, structured About content, and updated Map Guide content |

Melbourne 2050 is developed by FIT5120 S2 Team TP36 as a Monash University Industry Experience Studio Project.
