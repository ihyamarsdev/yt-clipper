FROM node:22-bookworm-slim AS node-runtime

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app/backend

RUN apt-get update \
    && apt-get install --no-install-recommends -y ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY --from=node-runtime /usr/local/bin/node /usr/local/bin/node

COPY backend/pyproject.toml ./pyproject.toml
COPY backend/src ./src

RUN pip install --upgrade pip \
    && pip install ".[media]"

EXPOSE 8000

CMD ["uvicorn", "interfaces.http.app:app", "--host", "0.0.0.0", "--port", "8000"]
