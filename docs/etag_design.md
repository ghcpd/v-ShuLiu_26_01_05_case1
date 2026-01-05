ETag design

How ETag values are computed

- ETags are strong validators computed from stable article fields: `id`,
  `updated_at`, and `body`.
- The implementation concatenates these fields with a separator and takes a
  SHA-256 hash, represented as a quoted string, e.g. `"<hex>"`.

Request / Response examples

Cache miss (200):

Request:
GET /api/articles/123

Response (200):
Headers:
ETag: "<hash>"
X-Cache-Status: MISS
Content-Type: application/json
Body: { id, title, body, updated_at }

Cache hit (304):

Request:
GET /api/articles/123
If-None-Match: "<hash>"

Response (304):
Headers:
ETag: "<hash>"
X-Cache-Status: HIT
(no response body)

Compatibility guarantees

- Legacy clients that do not send `If-None-Match` will continue to receive
  200 responses with the same JSON schema (id, title, body, updated_at).
- Error responses (non-2xx) are not modified.
- The cache headers are additive and preserve backward compatibility.
