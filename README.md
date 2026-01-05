# ETag / Conditional GET (backward-compatible)

This repository demonstrates adding strong ETag-based caching and
HTTP conditional GET (If-None-Match) support to an existing read-only
endpoint (`GET /api/articles/<id>`).

Key points
- Adds deterministic, strong `ETag` header per-article
- Supports `If-None-Match` → returns `304 Not Modified` when matching
- Preserves legacy behavior for clients that do not send conditional headers
- Adds `X-Cache-Status: HIT|MISS` for observability

Run tests

./run_tests

Compatibility

This is a backward-compatible improvement: legacy clients that do not send
`If-None-Match` continue to receive `200 OK` with the same JSON schema
(`id`, `title`, `body`, `updated_at`). New clients may reduce bandwidth
by using `If-None-Match` with the `ETag` header returned by the server.
