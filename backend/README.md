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
