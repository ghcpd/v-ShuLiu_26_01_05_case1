ETag / Conditional GET enhancement

This repository demonstrates adding ETag-based caching and conditional GET
support for a read-only article endpoint while remaining backward-compatible
with legacy clients.

Key points:
- Responses include a strong `ETag` header computed from `id`, `updated_at`,
  and a checksum of `body`.
- Clients can send `If-None-Match` to receive `304 Not Modified` when the
  resource is unchanged.
- Responses also include `X-Cache-Status: HIT|MISS` for observability.

Backward compatibility: legacy clients that do not send `If-None-Match`
continue to receive `200 OK` and the same JSON schema (`id`, `title`,
`body`, `updated_at`).

Run tests:

./run_tests
