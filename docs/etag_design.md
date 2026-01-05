# ETag Design for Article API

This document describes the design and implementation of ETag-based caching for the GET `/api/articles/<id>` endpoint.

## ETag Computation

ETag values are computed as a strong, deterministic hash of the article's stable fields:

- **Fields used**: `id`, `updated_at`, `body`
- **Algorithm**: SHA256 hash of the concatenated string `id|updated_at|body` (UTF-8 encoded)
- **Format**: Strong ETag in quotes, e.g., `"a1b2c3d4..."`

The ETag changes whenever any of the relevant fields change, ensuring cache invalidation when the article is updated.

## Request/Response Examples

### Cache Miss (200 OK)

When a client requests an article without `If-None-Match` or with a non-matching ETag:

**Request:**
```
GET /api/articles/123
```

**Response:**
```
HTTP/1.1 200 OK
Content-Type: application/json
ETag: "a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3"
X-Cache-Status: MISS

{
  "id": "123",
  "title": "Example Article",
  "body": "Article content...",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Cache Hit (304 Not Modified)

When a client sends `If-None-Match` with the current ETag:

**Request:**
```
GET /api/articles/123
If-None-Match: "a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3"
```

**Response:**
```
HTTP/1.1 304 Not Modified
ETag: "a665a45920422f9d417e4867efdc4fb8a04a1f3fff1fa07e998e86f7f7a27ae3"
X-Cache-Status: HIT
```

## Compatibility Guarantees

- **Legacy Clients**: Clients that do not send `If-None-Match` headers receive `200 OK` responses with the full JSON body, identical to the previous behavior except for the addition of `ETag` and `X-Cache-Status` headers.
- **JSON Schema**: The response body for `200 OK` maintains the same structure: `id`, `title`, `body`, `updated_at` with unchanged types.
- **Error Responses**: Non-2xx responses remain unchanged in status codes, body shape, and headers.
- **Idempotency**: Applying conditional request logic multiple times produces the same HTTP response for the same logical request.