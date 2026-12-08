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

Use Python 3.12 and Node.js 22 or newer. In Git Bash, start Django from the repository root:

```bash
cd backend
py -3.12 -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Set `SECRET_KEY` and `DATABASE_URL` in `backend/.env`. Use a development PostgreSQL database and its external URL if connecting to Render from your PC. An empty value enables the SQLite fallback for isolated checks. Keep `.env` private.

```bash
python manage.py migrate
python manage.py runserver
```

In a second Git Bash terminal at the repository root:

```bash
cd sdg-impact-dashboard
npm ci
cp -n .env.example .env
npm run dev
```

Open the URL Vite prints. With `VITE_API_BASE_URL=/api`, Vite sends local API requests to Django on port 8000.

## Import and review Daystar publications

The importer reads the Daystar University Repository's public structured article metadata. Author names, dates, DOI, abstract, and source links are used when supplied. It uses the repository identifier and DOI or canonical URL to avoid duplicate imports.

From `backend/` with the virtual environment active:

```bash
python manage.py import_daystar --limit 5 --dry-run
python manage.py import_daystar --limit 5
python manage.py createsuperuser
```

Sign in at `http://127.0.0.1:8000/admin/`. In **Publications**, filter for unpublished records, review their metadata and suggested tags, and choose **Publish selected reviewed records**. Re-imports with changed metadata return to review. Staff-vetted tags are preserved and obsolete automatic keyword tags are removed. Existing records retain their visibility after migration, so review any older scraper results that were stored as projects.

The public dashboard and exports count published records. Keyword scores indicate textual matches. Records display whether a tag is suggested or staff reviewed.

## Dashboard performance

The overview requests five recent records of each type. The public catalogue returns 20 records per page and loads full descriptions and classification details when a record is opened. The API caches the dashboard summary for up to 60 seconds. Configure the same `DASHBOARD_CACHE_URL` (a Redis URL) for API workers and import jobs to share cache entries and invalidate them immediately after a committed change. With the default in-memory cache, invalidation applies within the writing process, and other processes refresh when their entries expire.

## Build and checks

Run Django's tests from `backend/` with a development or dedicated test database connection:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Run frontend checks from `sdg-impact-dashboard/` with Python and the backend dependencies available on PATH:

```bash
npm run lint
npm run build
npx playwright install chromium
npm run test:e2e
```

Playwright starts isolated servers and uses a temporary SQLite database by default. Set `E2E_DATABASE_URL` only to a disposable PostgreSQL database. CI supplies PostgreSQL for Django and browser tests.

## Hosting

Use the [deployment and import runbook](./RENDER_GUIDE.md) for Render PostgreSQL, the Django web service, Vercel, and scheduled imports.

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

## Troubleshoot local API requests

With Django on port 8000 and Vite on port 5173, use `VITE_API_BASE_URL=/api` in the frontend .env file. Restart Vite after changing its environment. In Git Bash, check both connections:

```bash
curl -i http://127.0.0.1:8000/health/
curl -i http://127.0.0.1:5173/api/analytics/overall/
```

Django health should return HTTP 200 and the proxied dashboard request should return JSON containing `sdgs` and `project_growth`. If health returns 404 or the analytics response lacks those fields, confirm port 8000 is running Django from this checkout. A 503 from health means Django could not connect to the configured database.

Open the browser developer tools Console and look for `[SDG API]` request, response, and connection messages. The Django terminal logs route, status, duration, and request ID. Match the request ID in both places to follow a request. Browser API logging is on by default in development and opt-in elsewhere through `VITE_API_LOGGING=true`. Set `SDG_LOG_LEVEL=DEBUG` in the backend environment to log stored classification match counts. The import command also prints its start, page progress, and totals.
