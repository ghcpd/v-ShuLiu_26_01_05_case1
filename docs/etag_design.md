ETag design

How ETag values are computed

- ETag is a *strong* validator computed deterministically from stable
  article fields: `id`, `updated_at`, and `body`.
- Implementation: SHA-256 over the concatenation `id|updated_at|body`.
- ETag is represented as a quoted hex string, e.g. `"<sha256>"`.

Examples

Cache miss (first request or mismatched ETag)

Request:
GET /api/articles/42

Response (200):
HTTP/1.1 200 OK
Content-Type: application/json
ETag: "<sha256-hash>"
X-Cache-Status: MISS

{ "id": "42", "title": "...", "body": "...", "updated_at": "..." }

Cache hit (client sends matching If-None-Match)

Request:
GET /api/articles/42
If-None-Match: "<sha256-hash>"

Response (304):
HTTP/1.1 304 Not Modified
ETag: "<sha256-hash>"
X-Cache-Status: HIT

(no response body)

Compatibility guarantees

- JSON schema for `200 OK` responses is unchanged and remains
  compatible with legacy clients: `id`, `title`, `body`, `updated_at`.
- Error responses and their shapes are unchanged.
- The caching layer is idempotent: repeating the same conditional
  request yields the same HTTP response.
