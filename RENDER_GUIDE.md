# Hosting the SDG Impact Dashboard

The frontend is a static Vite app hosted on Vercel. The Django API and PostgreSQL database are hosted on Render.

> **Integration caveat:** the current frontend API paths and authentication flow do not match the retained Django API. Hosting the services does not by itself make every dashboard screen functional. See [Current integration status](./README.md#current-integration-status) before presenting the deployment as a working end-to-end demo.

## Render: Django API

Create a PostgreSQL database and a Python web service in the same region. Connect the repository and leave **Root Directory** blank.

| Setting | Value |
| --- | --- |
| Build command | `pip install -r requirements.txt && python backend/manage.py collectstatic --noinput` |
| Pre-deploy command | `python backend/manage.py migrate --noinput` |
| Start command | `gunicorn --chdir backend daystar_sdg.wsgi:application --bind 0.0.0.0:$PORT` |
| Python version | `3.12.13` |

Set these environment variables on the Render service:

| Variable | Value |
| --- | --- |
| `SECRET_KEY` | Generate a unique secret in Render |
| `DEBUG` | `False` |
| `DATABASE_URL` | Internal connection URL for the Render PostgreSQL database |
| `CORS_ALLOWED_ORIGINS` | Your Vercel site origin, such as `https://your-dashboard.vercel.app` |

The Django settings read `RENDER_EXTERNAL_HOSTNAME` automatically. If you use a custom API domain, add its host to `ALLOWED_HOSTS`.

## Vercel: React frontend

Import the repository, then set:

| Setting | Value |
| --- | --- |
| Root directory | `sdg-impact-dashboard` |
| Framework preset | Vite |
| Build command | `npm run build` |
| Output directory | `dist` |
| Environment variable | `VITE_API_BASE_URL=https://your-api.onrender.com/api` |

Add the API variable to Production and any Preview environments that you use, then redeploy. The `vercel.json` rewrite supports direct navigation to React Router routes. Use the backend's actual public URL, not a local address.

## Local development

Start Django from the `backend` directory:

```powershell
python manage.py migrate
python manage.py runserver
```

In another terminal, start Vite from `sdg-impact-dashboard`:

```powershell
npm ci
npm run dev
```

Vite proxies `/api` to `http://127.0.0.1:8000`. Configure `VITE_API_BASE_URL` to override the proxy. The `.env.example` files document the frontend and backend settings.

## Data and files

- Use PostgreSQL for deployed data; Render instance filesystems are not a durable database.
- Back up and test any SQLite-to-PostgreSQL data transfer before production use.
- Uploaded evidence is stored on the backend filesystem and requires persistent object/file storage for production.
- PDF/report generation may depend on native libraries that need to be installed in the hosting environment.
- Use approved, non-sensitive sample data in public portfolio deployments.
