ETag design and conditional GET behavior

How ETag values are computed
- The ETag is a strong validator computed as the SHA-256 hex digest of the
  concatenation of `id`, `updated_at`, and `body`, separated by `|`.
- The value is returned in standard ETag format with double-quotes, e.g.
  `"<sha256>"`.

Request / response examples

Cache miss (first request or changed resource):
- Request:
  GET /api/articles/1
- Response (200):
  Headers: ETag: "...", X-Cache-Status: MISS, Content-Type: application/json
  Body: {"id":"1","title":"...","body":"...","updated_at":"..."}

Cache hit (client sends matching If-None-Match):
- Request:
  GET /api/articles/1
  If-None-Match: "..."
- Response (304):
  Headers: ETag: "...", X-Cache-Status: HIT
  Body: <none>

Compatibility guarantees
- Legacy clients that do not send `If-None-Match` still receive `200 OK` with
  the same JSON fields and types (`id`, `title`, `body`, `updated_at`).
- Error responses and status codes are unchanged.
- Applying the caching layer repeatedly is idempotent: the same inputs map
  to the same outputs and headers.
