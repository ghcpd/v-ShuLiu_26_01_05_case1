# ETag Design and Implementation

## Overview

This document describes how ETags are computed, how conditional GET requests are handled, and the caching semantics of the `GET /api/articles/<id>` endpoint.

## ETag Computation

### Deterministic Hash

An ETag is a cryptographic hash computed from stable article fields:

```
parts = [id, updated_at, body]
payload = id + "|" + updated_at + "|" + body
ETag = "\"" + SHA256(payload) + "\""
```

The ETag is a **strong ETag** (indicated by the leading and trailing double quotes) that changes whenever any of these fields change:

- `id`: Article identifier
- `updated_at`: Timestamp of last modification
- `body`: Article content

### Implementation

The `compute_article_etag(article)` function in `cache_utils.py`:

1. Extracts the three key fields from the article dict
2. Joins them with a pipe separator (`|`)
3. Computes SHA-256 hash of the resulting bytes
4. Wraps the hash in quotes to create a strong ETag value

Example:

```python
article = {
    "id": "123",
    "title": "Example Article",
    "body": "Example body",
    "updated_at": "2024-01-01T00:00:00Z"
}

etag = compute_article_etag(article)
# Returns: "\"abc123def...xyz\""  (with actual SHA256 hash)
```

## Conditional GET Semantics

### Cache Miss (200 OK)

When a client does **not** send `If-None-Match` or the header value does **not** match the current ETag:

**Request:**
```
GET /api/articles/123 HTTP/1.1
Host: example.com
```

or

```
GET /api/articles/123 HTTP/1.1
Host: example.com
If-None-Match: "\"old-etag\""
```

**Response:**
```
HTTP/1.1 200 OK
Content-Type: application/json
ETag: "\"abc123def...xyz\""
X-Cache-Status: MISS

{
  "id": "123",
  "title": "Example Article",
  "body": "Example body",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

- Status: **200 OK**
- Body: Full article JSON (with unchanged schema)
- Headers: `ETag` and `X-Cache-Status: MISS`
- Internal: `cache_status = "miss"` in function return value

### Cache Hit (304 Not Modified)

When a client sends `If-None-Match` with a matching ETag:

**Request:**
```
GET /api/articles/123 HTTP/1.1
Host: example.com
If-None-Match: "\"abc123def...xyz\""
```

**Response:**
```
HTTP/1.1 304 Not Modified
ETag: "\"abc123def...xyz\""
X-Cache-Status: HIT

(empty body)
```

- Status: **304 Not Modified**
- Body: **None / Empty** (no JSON body in response)
- Headers: `ETag` and `X-Cache-Status: HIT`
- Internal: `cache_status = "hit"` in function return value

## Backward Compatibility

### Guarantees for Legacy Clients

Clients that do **not** send `If-None-Match` headers are unaffected by this feature:

1. **Status Code**: Still 200 OK
2. **JSON Schema**: Unchanged. Fields `id`, `title`, `body`, `updated_at` are present with the same types
3. **Behavior**: Identical to the original implementation, except for the presence of additional headers

### New Headers Are Optional

The new headers (`ETag`, `X-Cache-Status`) are **informational** and can be safely ignored by clients that don't understand HTTP caching.

### No Breaking Changes

- No existing endpoints removed or changed
- No HTTP methods changed
- No error response formats changed
- No removal of required response fields

## Implementation Details

### Request Evaluation

The `evaluate_conditional_request(article, if_none_match)` function:

1. Computes the current ETag for the article
2. Compares it to the provided `if_none_match` value (if any)
3. Returns the appropriate response structure:
   - **304 Not Modified** if ETags match
   - **200 OK** if ETags don't match or no `If-None-Match` provided

### Response Structure

Function returns a dict with:

```python
{
    "status_code": 200 or 304,
    "headers": {
        "ETag": "<current_etag>",
        "X-Cache-Status": "MISS" or "HIT",
        # For 200 responses only:
        "Content-Type": "application/json"
    },
    "body": article_dict,  # Only for 200 responses
    "cache_status": "miss" or "hit"
}
```

### No External Dependencies

- No external caching services (Redis, Memcached)
- No network calls
- All logic is deterministic and in-process
- Computation is fast (single SHA-256 hash per request)

## Testing

The test suite validates:

1. **Determinism**: Same article produces same ETag
2. **Uniqueness**: Different articles produce different ETags
3. **Conditional Logic**: If-None-Match correctly triggers 304 or 200
4. **Headers**: ETag and X-Cache-Status headers present and correct
5. **Body Handling**: 304 responses never include body, 200 responses always do
6. **Schema Preservation**: 200 responses keep original JSON schema
7. **Backward Compatibility**: Requests without If-None-Match work as before

Run tests with:

```bash
./run_tests
```
