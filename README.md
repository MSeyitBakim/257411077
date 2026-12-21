# Lookup – a small, self-hostable search engine

FastAPI + SQLite backend (crawler, inverted index, TF-IDF ranking, REST API) and a SvelteKit +
Tailwind frontend (search page and an administration area).

## ⚠ Read first

* **No authentication.** Every endpoint, including `POST /api/v1/crawl` and all CRUD, is open.
  Put the API and the admin UI behind authentication or a private network before exposing them.
* **Production storage:** SQLite is for development and single-host use; it is not durable on
  Vercel. See [docs/deployment.md](docs/deployment.md).
* **Crawl responsibly.** Set `CRAWLER_CONTACT`, respect robots.txt (done by default) and keep the
  per-host delay.

## Verification status of this delivery

The code was written in a sandbox **without network access**, so third-party packages could not be
installed. What was and was not actually executed:

| Area | Status |
|---|---|
| Backend core (URL policy, SSRF guard, text analysis, extractor, Bloom filter, migrations, triggers, index + TF-IDF search, queue, robots, crawler pipeline) | **Executed: 95 tests pass** (run with a minimal pytest stand-in, because `pytest` was unavailable; the tests are plain pytest and use only `assert`, fixtures, `parametrize`, `raises`, `approx`, `@pytest.mark.anyio`) |
| `scripts/bench.py` | Executed (2,000 pages, in-memory DB) |
| HTTP fetcher (`tests/test_fetcher.py`), FastAPI routes/schemas (`tests/test_api.py`), `app/main.py`, `app/worker.py` | **Written but never run** (need `httpx`/`fastapi`/`pydantic`). Byte-compiled only. Expect to fix small issues on first run. |
| Frontend | **Never installed, built, type-checked or browser-tested.** Only the pure helpers (`api/client.ts`, pagination/format utils) were executed under Node. Component code, Tailwind v4 setup, dependency version ranges and accessibility are unverified. |
| Lint / format / type check | Configured (ruff, prettier, eslint, svelte-check) but **not run**. |

First thing to do after unzipping: run the commands below and fix whatever surfaces.

## Quick start
```bash
# Backend (Python ≥ 3.12)
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m app.db.migrate
uvicorn app.main:app --reload            # API + docs at http://localhost:8000/docs
python -m app.worker                     # crawler worker (another terminal)

# Frontend (Node ≥ 20, npm)
cd apps/web
npm install
npm run dev                              # http://localhost:5173
```

Typical flow: open **Manage → Crawl jobs**, queue a crawl, make sure the worker is running, then
search on the home page. Pages can also be added by hand under **Manage → URLs**.

## Quality gates
```bash
cd backend  && pytest                    # tests
            && ruff check . && ruff format --check .
cd apps/web && npm test && npm run check && npm run lint
```
Format: `ruff format .` and `npx prettier --write .`. No Python type checker is configured.

## API (prefix `/api/v1`)
`GET /search?q=&page=&limit=` · `GET|POST /sites`, `GET|PATCH|DELETE /sites/{id}` ·
`GET|POST /urls`, `GET|PATCH|DELETE /urls/{id}` · `GET|POST /tags`, `GET|PATCH|DELETE /tags/{id}` ·
`POST /crawl` (202), `GET /crawl/jobs`, `GET /crawl/jobs/{id}` · `GET /health`, `GET /stats`.
Lists return `{items,total,page,limit}` (limit ≤ 100; search ≤ 50). Errors return
`{"error":{"code","message","details?"}}`. Interactive docs: `/docs`.

## Configuration
All settings are environment variables; see [.env.example](.env.example) for the full list.

## Design decisions and deviations from the brief
* **SQLite via the standard-library `sqlite3`** with repository classes and numbered SQL
  migrations instead of SQLAlchemy/Alembic (fewer dependencies; triggers and constraints do the
  integrity work). No separate `models/` package.
* **UI components:** shadcn-svelte and Ark UI were **not** integrated – they could not be installed
  or verified offline. Dialogs use the native `<dialog>` element (focus trap, Escape, inert
  background), tables are semantic, icons are inlined Lucide paths. Add the libraries later if you
  want their component set.
* **No stemming**; Turkish handled by accent-insensitive folding (see [docs/indexing.md](docs/indexing.md)).
* **One site per hostname**; crawls follow only same-host links.
* Bloom filter exists but is **disabled by default** (benefit unmeasured).

## Documentation
[architecture](docs/architecture.md) · [crawler](docs/crawler.md) · [indexing & ranking](docs/indexing.md) · [deployment](docs/deployment.md)
