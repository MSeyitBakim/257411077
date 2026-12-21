# Crawler

Scheduling and execution are separate. `POST /api/v1/crawl` validates the URL, creates a
`crawl_jobs` row and enqueues the seed in `crawl_urls`, then returns **202**. A worker
(`python -m app.worker`) claims rows and does the work. The database is the only authoritative
state; a worker can be killed at any time.

## Pipeline per URL
1. **Claim** atomically (`BEGIN IMMEDIATE`): oldest `pending` row that is due, or an `in_progress`
   row whose lease (`CRAWL_LEASE_S`) expired (crashed worker).
2. **robots.txt** (per origin, cached in `robots_cache`): 2xx → parsed; 4xx → allow all;
   5xx/network error/blocked → *disallow all* until the short error TTL expires (RFC 9309).
   `Crawl-delay` is honoured (capped at 30 s).
3. **Politeness**: at least `CRAWL_HOST_DELAY_S` between requests to one host *per worker process*.
4. **Fetch** (`SafeFetcher`): SSRF check on every hop, manual redirects (`CRAWL_MAX_REDIRECTS`),
   timeout, streamed body capped at `CRAWL_MAX_BYTES` (counted after decompression), HTML only.
5. **Extract**: title (`<title>` → `og:title` → first `<h1>`), description, visible text (scripts,
   styles, templates removed), same-host canonical, links, `meta robots` noindex/nofollow.
6. **Persist + index** in one transaction. Unchanged content (SHA-256) only refreshes metadata.
7. **Enqueue links**: only links on the *same host* as the page, within `max_depth` and `max_pages`.

## Failure handling
Retryable (timeout, network/DNS error, 408/425/429/5xx): back-off `CRAWL_RETRY_BASE_S × 2^(n-1)`
until `CRAWL_MAX_ATTEMPTS`. Permanent (other 4xx, robots, non-HTML, too large, blocked destination,
bad redirect): marked `failed` immediately. Job state: `queued → running → completed | failed`
(`failed` = nothing was crawled). Invalid transitions raise `InvalidStateError`.

## SSRF protection
Literal IPs and names such as `localhost`, `*.internal`, `*.local` are rejected when a crawl is
requested; hostnames are resolved before every fetch and every redirect hop, and *all* returned
addresses must be public (private, loopback, link-local, CGNAT, multicast, reserved, cloud metadata,
IPv4-mapped IPv6 are refused).

**Known limitation – DNS rebinding:** we resolve the name, then the HTTP client resolves it again.
A hostile DNS server could answer differently the second time. Mitigate at the network layer
(egress firewall / dedicated network for the worker). `CRAWL_ALLOW_PRIVATE_HOSTS=true` disables the
guard entirely and exists only for crawling a local test site.

## Bloom filter (optional, off by default)
`SeenUrlFilter` can answer "definitely never seen" without a database read. It is never the source
of truth: a positive is verified in SQLite, a saturated or disabled filter always defers to SQLite,
and inserts use `INSERT OR IGNORE`, so a stale filter cannot lose or duplicate URLs (tested). It is
rebuilt at worker start by streaming URLs from the database. In this design the saving is one
indexed `SELECT` per discovered link, which SQLite already does in microseconds, so keep it
disabled unless you measure a benefit.
