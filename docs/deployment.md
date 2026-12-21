# Deployment

## Local development
```bash
# backend
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
cp ../.env.example ../.env && set -a && source ../.env && set +a   # the app reads real environment variables
python -m app.db.migrate
uvicorn app.main:app --reload     # http://localhost:8000/docs
python -m app.worker              # separate terminal; add --once to drain the queue and exit

# frontend
cd apps/web && npm install && npm run dev   # http://localhost:5173, /api is proxied to :8000
```

## Vercel
Create **two** Vercel projects from the same repo:

| Project | Root directory | Notes |
|---|---|---|
| web | `apps/web` | SvelteKit with `@sveltejs/adapter-vercel`. Set `VITE_API_BASE_URL` to the API URL. |
| api | `backend` | `api/index.py` exposes the FastAPI `app`; `vercel.json` rewrites all paths to it. Set `CORS_ORIGINS` to the web URL. |

Browser → API traffic is cross-origin in production, so `CORS_ORIGINS` must list the web origin
exactly (scheme + host, no trailing slash). Alternatively put both behind one domain with
rewrites and leave `VITE_API_BASE_URL` empty.

## What does NOT work on Vercel (read this)
* **SQLite is not durable there.** Serverless instances have an ephemeral, per-instance filesystem;
  writes are lost and not shared. Local SQLite is for development and single-host deployments.
* **The crawler cannot run inside a function.** Functions have short time limits and no background
  processes. `POST /crawl` only enqueues; execution needs a long-running worker elsewhere.
* In-memory state (the Bloom filter, per-host delay table, `QueryAnalyzer`) is per instance.

## Production database requirements
Use a networked database all instances and the worker share (e.g. PostgreSQL, or a hosted
libSQL/Turso). The code currently targets SQLite's dialect through `sqlite3`; moving means
re-implementing `app/repositories/*`, the `transaction()` helper and the migrations, and replacing
the SQLite triggers/`INSERT OR IGNORE`/`ON CONFLICT` usages with the target's equivalents (Postgres
supports `ON CONFLICT` and triggers). Services and routes do not change. A read-only option: ship a
pre-built SQLite file with the API for a search-only deployment, with crawling done elsewhere.

## Single-host production
API and worker on one VM/container sharing a volume with the SQLite file (WAL mode is enabled).
Run migrations at deploy time, the worker under a process supervisor, and the API behind a reverse
proxy with HTTP authentication (see README: the API has no auth).
