Melbourne 2050

An interactive liveability platform for exploring how population growth, housing conditions, climate and environmental change may shape Greater Melbourne between 2026 and 2050.

Academic project: Monash University FIT5120 — Industry Experience Studio Project
Team: FIT5120 S2 Team TP36
Status: Active development

Table of Contents

Project Overview

Target Users

Current Implementation

Product Direction

System Architecture

Technology Stack

Repository Structure

Getting Started

Environment Variables

API Reference

Testing and Code Quality

Deployment

Current Iteration Notes

Security and Configuration

Development Workflow

Project Documentation

Version History

Project Overview

Melbourne 2050 is designed to help young adults understand how long-term urban change may affect where and how they live in Greater Melbourne. The platform aims to bring together reliable open data, present-day indicators and future projections in an accessible interface.

The intended product will allow users to explore locations, compare liveability dimensions and consider the trade-offs between population growth, housing and climate-related conditions. It supports evidence-based decision-making by presenting complex information through an interactive and understandable experience.

Target Users

The primary target users are young adults aged 18–30 who are considering their future housing, lifestyle and location options in Greater Melbourne.

The platform is intended to support users who want to:

identify areas that match their priorities;

understand current population, housing and environmental conditions;

compare locations across Greater Melbourne; and

explore how liveability conditions may change toward 2050.

Current Implementation

The current repository contains the initial full-stack foundation for the project.

Frontend

Responsive Vue 3 single-page application.

Home page with project introduction, liveability dimensions and discovery cards.

About page that loads active team-member information from the backend API.

Vue Router navigation foundation.

Reusable navigation, page-state, hero and discovery components.

Loading, error and retry states for API-dependent pages.

Centralised API request service.

Development fallback content for the home page.

Responsive layouts for desktop, tablet and mobile screens.

Backend

Django REST Framework API foundation.

Health-check endpoint for service monitoring.

Team-member endpoint backed by the Django ORM.

TeamMember database model and initial migration.

Django administration interface for managing team-member records.

Custom API exception response handling.

Request logging with rotating log files.

CORS configuration for frontend access.

WhiteNoise configuration for production static files.

Product Direction

The following capabilities represent the planned direction of Melbourne 2050. They are not all implemented in the current repository version.

Interactive map of Greater Melbourne.

Current-year and 2050 scenario views.

Population and growth indicators.

Housing-condition and affordability indicators.

Climate and environmental indicators.

User-controlled requirements and preferences.

Area selection and comparison.

Liveability guidance based on multiple dimensions.

Integration of authoritative open datasets and future projections.

System Architecture

flowchart LR
    U[User] --> F[Vue 3 Frontend]
    F --> A[Django REST API]
    A --> D[(SQLite Database)]
    F -. deployment .-> S[Azure Static Web Apps]
    A -. deployment .-> W[Azure App Service]

The Vue frontend communicates with the Django backend through JSON API requests. The current backend uses SQLite for local and application data storage. GitHub Actions workflows are configured to deploy the frontend to Azure Static Web Apps and the backend to Azure App Service.

Technology Stack

Layer

Technology

Purpose

Frontend

Vue 3.5

Component-based user interface

State management

Pinia 4

Shared frontend state foundation

Routing

Vue Router 5

Client-side page navigation

Build tool

Vite 8

Development server and production build

Frontend testing

Vitest 4, Vue Test Utils, jsdom

Component and unit testing

Frontend quality

ESLint, Oxlint, Prettier

Linting and formatting

Backend

Django 6.1

Server-side application framework

API

Django REST Framework 3.18

JSON API development

Database

SQLite

Current application database

Cross-origin access

django-cors-headers

Frontend-to-backend access control

Production server

Gunicorn

Django WSGI application server

Static files

WhiteNoise

Backend static-file serving

Deployment

Azure Static Web Apps, Azure App Service

Frontend and backend hosting

Automation

GitHub Actions

Build, validation and deployment workflows

Repository Structure

melbourne-2050/
├── .github/
│   └── workflows/
│       ├── azure-static-web-apps-calm-water-0d39f2800.yml
│       └── project-setup_melbourne2050-api.yml
├── backend/
│   ├── config/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   ├── core/
│   │   ├── migrations/
│   │   ├── admin.py
│   │   ├── exceptions.py
│   │   ├── middleware.py
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── .env.example
│   ├── manage.py
│   └── requirements.txt
├── docs/
├── frontend/
│   ├── public/
│   │   └── staticwebapp.config.json
│   ├── src/
│   │   ├── __tests__/
│   │   ├── components/
│   │   ├── router/
│   │   ├── services/
│   │   ├── stores/
│   │   ├── styles/
│   │   ├── views/
│   │   ├── App.vue
│   │   └── main.js
│   ├── .env.example
│   ├── package.json
│   ├── vite.config.js
│   └── vitest.config.js
├── .gitignore
└── README.md

Getting Started

Prerequisites

Install the following software before running the project:

Git

Python 3.12

Node.js 22.18 or later

npm, included with Node.js

The frontend package configuration accepts Node.js ^22.18.0 or >=24.12.0. Python 3.12 is used by the backend deployment workflow.

1. Clone the Repository

git clone https://github.com/FIT5120-S2-TP36/melbourne-2050.git
cd melbourne-2050

Because the repository is private, the GitHub account performing the clone must have repository access.

2. Set Up the Backend

Open a terminal in the repository root and run:

cd backend
python -m venv .venv

Activate the virtual environment.

macOS or Linux:

source .venv/bin/activate

Windows PowerShell:

.venv\Scripts\Activate.ps1

Install the backend dependencies:

python -m pip install --upgrade pip
pip install -r requirements.txt

Create the local environment file:

macOS or Linux:

cp .env.example .env

Windows PowerShell:

Copy-Item .env.example .env

Open backend/.env and provide a development secret key:

DJANGO_SECRET_KEY=replace-with-a-long-random-development-secret
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:5173
DJANGO_LOG_LEVEL=INFO

Apply the database migrations and start the backend:

python manage.py migrate
python manage.py runserver

The backend will be available at:

http://127.0.0.1:8000/

3. Optional: Create an Administrator

Create a Django administrator account:

python manage.py createsuperuser

Start the server and open:

http://127.0.0.1:8000/admin/

The administration interface can be used to create, order, activate and deactivate TeamMember records displayed by the About page.

4. Set Up the Frontend

Open a second terminal from the repository root:

cd frontend
npm ci

Create the local frontend environment file:

macOS or Linux:

cp .env.example .env

Windows PowerShell:

Copy-Item .env.example .env

Confirm that frontend/.env contains:

VITE_API_BASE_URL=http://127.0.0.1:8000/api

Start the development server:

npm run dev

Open the URL displayed by Vite, normally:

http://localhost:5173/

The backend and frontend must run in separate terminals during local full-stack development.

Environment Variables

Frontend

Variable

Required

Local value

Description

VITE_API_BASE_URL

Yes

http://127.0.0.1:8000/api

Base URL used by the frontend API service

Backend

Variable

Required

Default/example

Description

DJANGO_SECRET_KEY

Yes

No default

Django cryptographic secret; never commit the real value

DJANGO_DEBUG

No

False

Enables Django debug mode when set to True

DJANGO_ALLOWED_HOSTS

No

127.0.0.1,localhost

Comma-separated permitted hostnames

CORS_ALLOWED_ORIGINS

No

http://localhost:5173

Comma-separated permitted frontend origins

DJANGO_LOG_LEVEL

No

INFO

Root application logging level

The backend environment template also contains DB_NAME, DB_USER, DB_PASSWORD, DB_HOST and DB_PORT. These values are reserved for future external database configuration; the current settings.py uses SQLite.

API Reference

Local API base URL:

http://127.0.0.1:8000/api

Health Check

GET /api/health/

Example response:

{
  "status": "ok",
  "service": "melbourne-2050-backend"
}

Active Team Members

GET /api/team/

Example response:

{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Example Member",
      "role": "Example Role",
      "bio": "Example biography.",
      "image_url": "https://example.com/profile.jpg",
      "display_order": 1
    }
  ]
}

Only TeamMember records with is_active=True are returned. Results are ordered by display_order and then by name.

Error Response Format

Handled API errors use the following structure:

{
  "success": false,
  "error": {
    "status": 400,
    "details": {}
  }
}

Unexpected server errors return a generic message without exposing internal exception details.

Testing and Code Quality

Frontend Commands

Run these commands from frontend/:

Command

Purpose

npm run dev

Start the Vite development server

npm run build

Create the production build in frontend/dist/

npm run preview

Preview the production build locally

npm run test:unit

Run Vitest in watch mode

npm run test:unit -- --run

Run the frontend test suite once

npm run lint

Run Oxlint and ESLint with automatic fixes

npm run format

Format frontend source files with Prettier

Backend Commands

Run these commands from backend/ with the virtual environment activated:

Command

Purpose

python manage.py check

Run Django system checks

python manage.py test

Run the Django test suite

python manage.py makemigrations

Create migrations after model changes

python manage.py migrate

Apply database migrations

python manage.py collectstatic --noinput

Collect production static files

Before submitting a pull request, contributors should run at least:

# Frontend
cd frontend
npm run lint
npm run test:unit -- --run
npm run build

# Backend
cd ../backend
python manage.py check
python manage.py test

Deployment

Frontend

The frontend is configured for Azure Static Web Apps and is deployed automatically when changes are pushed to main. Pull requests targeting main also receive temporary preview deployments.

Current frontend deployment:

https://calm-water-0d39f2800.7.azurestaticapps.net

The deployment workflow:

uses frontend/ as the application directory;

creates the production build in frontend/dist/;

supplies the production API base URL during the build; and

applies the SPA navigation fallback from staticwebapp.config.json.

Backend

The backend workflow is configured to:

use Python 3.12;

install backend/requirements.txt;

run python manage.py check;

upload the backend as a workflow artifact; and

deploy the artifact to the melbourne2050-api Azure App Service.

Configured production API base URL:

https://melbourne2050-api-faevc8csd5d2ccgp.australiaeast-01.azurewebsites.net/api

Deployment credentials are stored as GitHub Actions secrets and must never be committed to the repository.

Current Iteration Notes

The following items are visible in the current main branch and should be addressed as the build develops:

The Home page requests GET /api/home/, but the current backend only registers /api/health/ and /api/team/. Development mode uses local fallback content; production requires a matching Home API endpoint or a frontend content change.

The navigation and start button link to /today and /2050, but these routes are not yet registered in frontend/src/router/index.js.

The existing frontend unit test still expects the original Vue template text (You did it!) and should be replaced with tests for the current application.

backend/core/tests.py currently contains no substantive backend test cases.

The backend environment template lists external database variables, while the current Django settings use SQLite.

The latest inspected backend workflow completed installation and Django system checks successfully, but the Azure deployment job stopped at the Azure login step. The deployment credentials or federated identity configuration should be checked before relying on automatic backend deployment.

Open-data ingestion, map views, projections and location comparison are planned capabilities and are not yet present in the current codebase.

Recording these items openly distinguishes implemented functionality from the product roadmap and provides a clear basis for Iteration planning, LeanKit cards and future testing.

Security and Configuration

Never commit .env files, API keys, passwords, access tokens or Azure credentials.

Keep DJANGO_SECRET_KEY secret and use a different value in each environment.

Set DJANGO_DEBUG=False in production.

Restrict DJANGO_ALLOWED_HOSTS and CORS_ALLOWED_ORIGINS to approved production domains.

Keep deployment credentials in GitHub Actions secrets or the Azure configuration.

Review logs before sharing them because request paths and operational information may be recorded.

Apply Django migrations and dependency updates through reviewed changes.

Do not store real test-user credentials in this README. Provide required mentor credentials separately through the Project Governance Portfolio.

Development Workflow

Update the local main branch:

git switch main
git pull origin main

Create a short-lived feature branch:

git switch -c feature/short-description

Make and test the changes.

Commit with a clear message:

git add .
git commit -m "Add concise description of change"

Push the branch:

git push -u origin feature/short-description

Open a pull request to main, describe the change and testing evidence, and request review before merging.

Do not commit directly to main unless the team has explicitly agreed to that workflow.

Project Documentation

Supporting governance and delivery evidence should be maintained in the Project Governance Portfolio, including:

team and platform information;

planning, weekly and mentor meeting records;

product-discovery and design artefacts;

usability-testing videos and findings;

Iteration Build reports;

functional test plans, cases and results;

system architecture documentation;

project risks and mitigations;

Iteration retrospectives;

Data Management Plans;

Security Plans; and

product, support and maintenance handover documents.

This README provides the repository-level technical entry point. It does not replace the more detailed governance, data, security, testing or handover documentation.

Version History

Version

Date

Summary

0.1

August 2026

Initial Vue and Django project foundation

0.2

August 2026

Home and About interfaces, TeamMember API, Azure workflows and deployment configuration

Update this table at the end of each Iteration so the README continues to reflect the implemented product.

Melbourne 2050 is developed by FIT5120 S2 Team TP36 as a Monash University Industry Experience Studio Project.
