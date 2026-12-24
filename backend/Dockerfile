
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY backend/requirements.txt /app/requirements.txt
COPY ai_engine/requirements.txt /ai_engine/requirements.txt

RUN pip install --no-cache-dir -r /app/requirements.txt

RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && mkdir -p /data/chroma \
    && chown -R appuser:appuser /data/chroma

COPY --chown=appuser:appuser backend/ /app/
COPY --chown=appuser:appuser ai_engine/ /ai_engine/

ENV AI_ENGINE_PATH=/ai_engine

USER appuser

CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 1 --threads 8 --timeout 120"]
