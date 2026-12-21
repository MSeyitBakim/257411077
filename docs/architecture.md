# Architecture

```
Browser ──► SvelteKit (apps/web) ──► FastAPI (backend) ──► SQLite
                                         ▲
                       python -m app.worker (crawler) ──┘   (same database, separate process)
```

## Layers (backend/app)

| Layer | Responsibility | Depends on |
|---|---|---|
| `api/routes` | HTTP only: parse, call a service, shape the response | services, schemas |
| `services` | Business rules, transactions, ranking, crawling | repositories, core |
| `repositories` | All SQL. One class per aggregate | `sqlite3` connection |
| `db` | Connection setup, `transaction()`, numbered `.sql` migrations | – |
| `core` | Settings, errors, URL normalization, SSRF guard, logging | – |

Services return plain dicts/dataclasses; Pydantic schemas exist only at the HTTP edge. Repositories
are the database boundary: replacing SQLite means re-implementing those classes (see
`deployment.md`). There is deliberately no ORM and no `models/` package – rows are dicts and the
schema lives in `db/migrations`.

## Data model

`sites` 1─* `pages` 1─* `postings`; `sites` *─* `tags` through `site_tags`.
`crawl_jobs` 1─* `crawl_urls` (the persistent frontier). `robots_cache` per origin.
`term_stats` / `corpus_stats` hold document frequencies and the document count.

- `sites.base_domain` is the normalized hostname (unique): **one site per hostname**. `www.` is
  not stripped and no Public Suffix List is used, so `a.example.com` and `example.com` are
  different sites.
- `sites.tag_list` is a JSON cache derived from `site_tags`; it is only written by
  `SiteRepository.refresh_tag_list`, which runs in the same transaction as any tag change.
- Foreign keys are enforced (`PRAGMA foreign_keys=ON`). Deleting a site cascades to its pages and
  postings; deleting a tag removes the links and refreshes affected sites. Crawl-queue rows are not
  tied to sites (`crawl_urls.job_id` is `SET NULL` when a job is deleted).
- Statistics are maintained by **SQLite triggers** on `postings` and `pages`, so even cascaded
  deletes cannot leave stale document frequencies.

## Transactions

Connections run in autocommit mode; writes use `transaction()` (`BEGIN IMMEDIATE`, or a
`SAVEPOINT` when nested). Each API request gets its own connection, closed in a dependency's
`finally`. Route handlers are synchronous so FastAPI runs them in its thread pool and the
event loop is never blocked by SQLite. The crawler never `await`s inside a transaction.

## Errors

All errors use `{"error": {"code", "message", "details?"}}`. Domain errors map to 404/409/422;
anything unexpected is logged (structured JSON) and returned as a generic 500.
