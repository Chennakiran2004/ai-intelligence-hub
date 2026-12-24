# Backend operations

The backend uses PostgreSQL for durable data, Redis for Celery, ChromaDB for vectors, and OpenAI embeddings (`text-embedding-3-small` by default).

## Local setup

Copy `.env.example` to `.env`, set the Django, PostgreSQL, OpenAI, and Tavily credentials, then install from the repository root:

```bash
python -m venv backend/venv
backend/venv/bin/pip install -r backend/requirements.txt
```

Start PostgreSQL and Redis, then run these processes from `backend/`:

```bash
./venv/bin/python manage.py migrate
./venv/bin/python manage.py runserver
./venv/bin/celery -A config worker -l info
./venv/bin/celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

Run exactly one Beat scheduler. Daily generation defaults to midnight Asia/Kolkata; set `DAILY_DIGEST_HOUR` and `DAILY_DIGEST_MINUTE` to change it.

## Docker Compose

Copy `.env.example` to `.env` in this directory and set secrets. From `backend/`, run `docker compose up --build`. Compose starts PostgreSQL, Redis, Django (including migrations), one worker, and one Beat scheduler, with persistent PostgreSQL and Chroma volumes.

## API additions

- `GET /api/jobs/` and `GET /api/jobs/<uuid>/` provide user-scoped generation tracking and result links.
- `GET /api/notifications/unread/`, `PATCH /api/notifications/<id>/read/`, and `POST /api/notifications/mark-all-read/` manage in-app notifications.
- `GET /api/search/semantic/?q=...&limit=10` searches shared news and the requesting user's private research. `POST /api/search/` remains supported.
- `python manage.py backfill_semantic_index --batch-size 100` indexes existing records in resumable, idempotent batches.

Vector indexing failures are logged and do not roll back PostgreSQL persistence. Re-run the backfill command to recover missed documents.

## Deploy on Render with Neon

Create a Render **Web Service** from this repository: runtime Docker, Dockerfile path `backend/Dockerfile`, build context the repository root, health check path `/api/health/`. The container runs migrations on start.

Environment variables:

| Name | Value |
|---|---|
| `SECRET_KEY` | a long random string |
| `DATABASE_URL` | the connection string from Neon |
| `CORS_ALLOWED_ORIGINS` | the frontend's address, e.g. `https://your-app.vercel.app` |
| `OPENAI_API_KEY`, `TAVILY_API_KEY` | your keys |
| `JOB_RUNNER` | `thread` (no Redis or worker needed) |
| `CRON_SECRET` | a random string, only for the daily summary |

`ANTHROPIC_API_KEY` is optional (fallback model). Remove any old `ANTHROPIC_MODEL=claude-3-5-haiku-latest`; that model is retired.

With `JOB_RUNNER=thread`, news and research run inside the web service. A job cut off by a restart is marked failed after 20 minutes.

**Daily summary:** there is no Celery beat on a single web service, so have a scheduler (for example cron-job.org) call this once a day:

```bash
curl -X POST https://YOUR-SERVICE.onrender.com/api/jobs/run-daily/ -H "X-Cron-Secret: YOUR_SECRET"
```

The vector index lives on the server's disk and is lost on redeploy unless you attach a persistent disk. Search still finds matching words from the database.

**Frontend:** set `VITE_API_BASE_URL=https://YOUR-SERVICE.onrender.com/api` and build. Page reloads need every path to serve `index.html`: `vercel.json` and `public/_redirects` cover Vercel and Netlify; on a Render static site add a rewrite from `/*` to `/index.html`.
