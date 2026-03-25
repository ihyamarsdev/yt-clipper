# Alpine-based Python backend
FROM python:3.11-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app/backend

# Install runtime dependencies only
RUN apk add --no-cache \
    ffmpeg \
    libressl \
    libffi \
    zlib \
    libjpeg-turbo \
    musl

# Copy application code
COPY backend/pyproject.toml ./pyproject.toml
COPY backend/src ./src

# Install Python dependencies
RUN pip install --upgrade pip \
    && pip install ".[media]"

# Create non-root user for security
RUN addgroup -g 1001 -S appgroup && \
    adduser -u 1001 -S appuser -G appgroup && \
    chown -R appuser:appgroup /app/backend

USER appuser

EXPOSE 8000

CMD ["uvicorn", "interfaces.http.app:app", "--host", "0.0.0.0", "--port", "8000"]
