# Daystar SDG Impact Dashboard

A portfolio project exploring how a university can organize research and project evidence around the United Nations Sustainable Development Goals (SDGs). It pairs a React dashboard with a Django REST API and a relational data model for projects, publications, departments, researchers, SDGs, and classifications.

## What is included

- React 18, Vite, React Router, Tailwind CSS, and Recharts dashboard UI.
- Django REST Framework API and PostgreSQL-oriented data model.
- SDG classification services and report-generation code.
- Render deployment guidance for the API and Vercel guidance for the static frontend.

## Technology

| Area | Technology |
| --- | --- |
| Frontend | React, Vite, JavaScript, Tailwind CSS |
| API | Python, Django, Django REST Framework |
| Data | PostgreSQL in production; SQLite is configured for local development |
| Hosting | Vercel (frontend), Render (API and PostgreSQL) |

## Run locally

Use Python 3.12 and Node.js 22 or newer.

### Backend

In PowerShell:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python manage.py migrate
python manage.py runserver
```

Set `SECRET_KEY` and, if desired, `DATABASE_URL` in `backend/.env`. Without `DATABASE_URL`, local settings use SQLite. Do not commit `.env`.

### Frontend

In a second terminal:

```powershell
cd sdg-impact-dashboard
npm ci
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://localhost:5173`). In development, the Vite server proxies `/api` requests to `http://127.0.0.1:8000`. Set `VITE_API_BASE_URL` in `sdg-impact-dashboard/.env` to override that default.

## Build and checks

```powershell
cd sdg-impact-dashboard
npm run lint
npm run build
```

```powershell
cd backend
python manage.py check
python manage.py test
```

Vite writes the production frontend to `sdg-impact-dashboard/dist/`.

## Hosting

- **Frontend:** Import the repository in Vercel; set the root directory to `sdg-impact-dashboard`, the build command to `npm run build`, and the output directory to `dist`. Configure `VITE_API_BASE_URL` to your deployed API base URL, ending in `/api`. The included Vercel rewrite supports React Router page refreshes.
- **Backend:** Deploy the root `backend/` Django project to Render with PostgreSQL. Set `SECRET_KEY`, `DATABASE_URL`, `DEBUG=False`, and `CORS_ALLOWED_ORIGINS` for the deployed frontend origin. The Render build/start commands and environment notes are in [RENDER_GUIDE.md](./RENDER_GUIDE.md).

## Current integration status

The frontend compiles, but it is not yet a verified end-to-end deployment. The UI currently requests routes such as `/api/activities/`, `/api/sdg/`, `/api/reports/summary/`, and `/api/token/`; the retained Django backend exposes a different API contract, including `/api/projects/`, `/api/publications/`, `/api/sdgs/`, analytics routes, and no JWT token route. Aligning the API contract and authentication is required before claiming that all dashboard pages work against the backend.

Some dashboard visualizations also contain presentation/demo values rather than metrics backed by the API. Treat them as illustrative until connected to verified data.

## Repository layout

```text
backend/                 Django project and impact_tracker app
sdg-impact-dashboard/    React/Vite frontend
.github/workflows/       Continuous integration
RENDER_GUIDE.md          Render and Vercel deployment notes
```

## Security and data

- Keep `.env` files and production credentials out of Git; use hosting-provider environment variables.
- Use PostgreSQL for deployed data. A local SQLite database is development data, not a production backup.
- Do not publish real personal, institutional, or research data in a public demo.

## Contributors

- Michelle Jemator — Frontend
- Vivian Njoroge — Frontend
- Cathy Matu — Backend
- Raphael Osindi — Backend
