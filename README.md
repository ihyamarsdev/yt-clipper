# YT Clipper

YT Clipper is a Docker-based web application for generating short MP4 clips
from YouTube videos. The stack uses:

- `frontend/`: Next.js UI
- `backend/`: FastAPI API
- `worker/`: background video download, clip generation, and cleanup
- `infra/compose/docker-compose.yml`: local runtime orchestration

This guide is written so the project can be used comfortably from Google
Antigravity IDE.

## What Antigravity IDE Needs

To work with this project inside Antigravity IDE, make sure the environment can:

- open the repository as a normal local workspace
- run terminal commands from the project root
- access Docker and Docker Compose
- expose local ports `3000` and `8000`

If Antigravity is connected to a remote workspace, Docker must be installed in
that workspace, not only on your local machine.

## Project Structure

```text
backend/
frontend/
worker/
infra/compose/docker-compose.yml
.env.example
README.md
```

## First-Time Setup in Antigravity IDE

1. Open the repository root in Antigravity IDE.
2. Open the integrated terminal.
3. Create the runtime env file:

```bash
cp .env.example .env
```

4. Start the full stack:

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml up --build -d
```

5. Open the app in the Antigravity browser preview or a browser tab:

- Frontend: `http://localhost:3000`
- API health check: `http://localhost:8000/health`

## Daily Workflow in Antigravity IDE

### Start services

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml up -d
```

### Rebuild after code changes

Rebuild the service you changed:

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml up --build -d frontend
docker compose --env-file .env -f infra/compose/docker-compose.yml up --build -d api worker
```

### Stop services

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml down
```

### Watch logs

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml logs -f frontend
docker compose --env-file .env -f infra/compose/docker-compose.yml logs -f api
docker compose --env-file .env -f infra/compose/docker-compose.yml logs -f worker
```

## Using the Application

1. Open `http://localhost:3000`.
2. Paste a direct YouTube video URL.
3. Enter start and end time in seconds.
4. Click `Generate Clip`.
5. Wait for the status to move forward.
6. Download the MP4 when the job becomes ready.

Clip requests are limited to 5 minutes.

## Source Video Management

The app now supports source-video reuse so the same YouTube video does not need
to be downloaded repeatedly.

### How it works

- The first clip request for a video downloads and caches the source video.
- Later clip requests for the same `videoId` reuse the cached source.
- The UI shows whether a request used a cache `hit` or `miss`.

### In the frontend

The homepage includes a `Cached source videos` section where you can:

- view cached source videos
- see when they were cached and last reused
- delete a cached source video manually

### In the backend

Available endpoints:

- `POST /clip-jobs`
- `GET /clip-jobs/{jobId}`
- `GET /clip-jobs/{jobId}/download`
- `GET /source-videos`
- `DELETE /source-videos/{videoId}`

## AI Configuration

The auto-clip screen can use AI in two server-side modes:

- `OPENAI_API_KEY`: standard OpenAI API access
- `CHATGPT_OAUTH_AUTH_FILE`: ChatGPT OAuth credentials stored on the server

### Option 1: OpenAI API key

Set these env vars before starting the stack:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini
```

### Option 2: ChatGPT OAuth

The backend now exposes:

- `GET /ai/status`
- `GET /ai/oauth/login`
- `GET /ai/oauth/callback`

Open the Auto Clip page and click `Connect ChatGPT OAuth` to start the browser flow.
After the callback succeeds, refresh the page and run AI analysis again.

Default OAuth env vars:

```env
CHATGPT_OAUTH_AUTH_FILE=/app/data/chatgpt-oauth.json
CHATGPT_OAUTH_MODEL=gpt-5.1-codex-mini
CHATGPT_OAUTH_REDIRECT_URI=http://localhost:8000/ai/oauth/callback
```

This OAuth flow is intended for local or single-operator use because the
credentials are stored server-side and shared by the app.

## Antigravity IDE Tips

### Use split terminals

Recommended terminal layout inside Antigravity IDE:

- terminal 1: `docker compose ... logs -f api`
- terminal 2: `docker compose ... logs -f worker`
- terminal 3: ad hoc commands like `curl`, rebuilds, or cleanup

### Useful checks while debugging

Check API health:

```bash
curl http://localhost:8000/health
```

List cached source videos:

```bash
curl http://localhost:8000/source-videos
```

Create a clip job manually:

```bash
curl -X POST http://localhost:8000/clip-jobs \
  -H "Content-Type: application/json" \
  -d '{"sourceUrl":"https://www.youtube.com/watch?v=dQw4w9WgXcQ","startTimeSeconds":10,"endTimeSeconds":20}'
```

### When the frontend changes do not appear

Rebuild only the frontend container:

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml up --build -d frontend
```

### When the API or worker changes do not appear

Rebuild the backend services:

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml up --build -d api worker
```

## Troubleshooting

### `OPTIONS /clip-jobs` returns `405`

The API should already allow CORS from `http://localhost:3000`. If this happens
again, verify `.env` exists and the API container was rebuilt after backend
changes.

### Job stays `queued`

Check the worker logs. The worker should claim queued jobs and move them forward.

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml logs -f worker
```

### Frontend loads without styling

Rebuild the frontend container so the latest CSS and package config are used.

```bash
docker compose --env-file .env -f infra/compose/docker-compose.yml up --build -d frontend
```

### Docker command fails in Antigravity IDE

Antigravity must have access to the Docker daemon in the workspace where the
repo is opened. If Docker works on your machine but not in Antigravity, the IDE
workspace runtime is the issue, not the app itself.

## Recommended Antigravity Flow

If you want the smoothest experience in Antigravity IDE, use this order:

1. Open repo
2. Create `.env`
3. Run Compose
4. Open frontend preview
5. Keep API and worker logs visible in separate terminals
6. Test clip generation from the UI
7. Use the source-video manager to monitor cache reuse
