FROM golang:1.21-alpine AS builder

RUN apk add --no-cache git

WORKDIR /build

COPY go.mod ./
RUN go mod download

COPY . .

RUN CGO_ENABLED=0 GOOS=linux go build -o worker ./cmd/worker

FROM alpine:3.19

RUN apk add --no-cache \
    ffmpeg \
    python3 \
    py3-pip \
    nodejs \
    ca-certificates \
    && pip3 install --no-cache-dir --break-system-packages yt-dlp youtube-transcript-api

WORKDIR /app

COPY --from=builder /build/worker /app/worker
COPY scripts/fetch_subtitles.py /app/fetch_subtitles.py

RUN mkdir -p /app/data /app/data/output

ENV CLIP_STORAGE_ROOT=/app/data \
    CLIP_OUTPUT_ROOT=/app/data/output \
    CLIP_RETENTION_MINUTES=30 \
    DRAGONFLY_ADDR=dragonfly:6379 \
    YTDLP_JS_RUNTIME=node \
    WORKER_CONCURRENCY=2 \
    LOG_LEVEL=INFO

ENTRYPOINT ["/app/worker"]
