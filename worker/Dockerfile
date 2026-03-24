FROM node:22-bookworm-slim AS node-runtime

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app:/app/backend/src:/app/worker/src \
    PIP_NO_CACHE_DIR=1

WORKDIR /app/worker

RUN apt-get update \
    && apt-get install --no-install-recommends -y ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY --from=node-runtime /usr/local/bin/node /usr/local/bin/node

COPY backend/pyproject.toml /app/backend/pyproject.toml
COPY backend/src /app/backend/src
COPY worker/src /app/worker/src

RUN pip install --upgrade pip \
    && pip install "/app/backend[media]"

CMD ["python", "src/jobs/clip_worker.py"]
