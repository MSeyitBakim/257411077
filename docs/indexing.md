# Indexing and search

## Text normalization
`fold()`: Unicode NFKC → map `İ I ı` to `i` → case-fold → NFD → drop combining marks → NFC.
Result: case- and accent-insensitive matching, e.g. `ÇALIŞMA`, `çalışma`, `calisma` are one token
and `ISPARTA`/`Isparta`/`ısparta` are one token. Trade-off: words differing only by those letters
(`sık`/`sik`) collide. Tokens are runs of Unicode letters/digits (underscore splits), length 2–64.
Stop words (small English + Turkish lists, extendable via `EXTRA_STOP_WORDS`) are removed. No
stemming (it would need a language-specific dependency; `araba` ≠ `arabalar` for now).

## Index
`postings(term, page_id, tf_title, tf_description, tf_body)` – a primary-key lookup per query term –
plus `term_stats(term, df)` and `corpus_stats(doc_count)` kept consistent by triggers. Re-indexing a
page replaces its postings in the same transaction as the content change, so edits and deletes never
leave stale terms. `PageService.rebuild_index()` rebuilds everything from stored page text.

## Ranking (TF-IDF)
```
score(d, q) = length_norm(d) · Σ_t qw(t) · idf(t) · ( w_title·tf(c_title) + w_desc·tf(c_desc) + w_body·tf(c_body) )
tf(c)  = 1 + ln(c)  (c > 0)             idf(t) = ln((N+1)/(df+1)) + 1
length_norm(d) = 1 / (1 + ln(1 + doc_length))
```
Defaults: `w_title=3, w_desc=2, w_body=1`. Any matching term makes a document a candidate (OR
semantics), so pages matching more query terms rank higher. Ties break on ascending page id, which
makes pagination stable. Candidate scoring happens in Python over the matching postings, so cost
grows with the number of postings of the query terms; run `python scripts/bench.py` to measure.

## Synonyms
`app/data/synonyms.json` (or `SYNONYMS_FILE`) lists symmetric groups. Each query term expands to at
most `MAX_SYNONYMS_PER_TERM` single-word synonyms weighted `SYNONYM_WEIGHT` (0.5); originals weigh
1.0. Multi-word entries are ignored (the index is token based).

## Query validation
Blank → 422; longer than `MAX_QUERY_LENGTH` → 422; only stop words → 200 with no results. Queries
are always bound parameters (never interpolated) and results are returned as data, never HTML.
