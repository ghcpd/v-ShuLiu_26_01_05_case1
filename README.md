# ETag-Based Caching for Articles API

This repository provides an HTTP API service with support for **ETag-based caching and conditional GET requests**.

## Feature Overview

The `GET /api/articles/<id>` endpoint now supports HTTP conditional requests to reduce bandwidth and improve performance:

- **ETag Headers**: Every successful response includes a strong ETag header that uniquely identifies the current article version
- **Conditional Requests**: Clients can send `If-None-Match` headers with previously received ETags
- **304 Not Modified**: When an ETag matches, the server responds with `304 Not Modified` and no body
- **Cache Status Headers**: Responses include `X-Cache-Status: MISS` (200) or `X-Cache-Status: HIT` (304) for observability

## Backward Compatibility

**This is a fully backward-compatible improvement.** Legacy clients that do not send `If-None-Match` headers will continue to receive the same behavior as before (200 OK with full JSON body), with the addition of:

- `ETag` header
- `X-Cache-Status: MISS` header

The JSON schema remains unchanged: all existing fields (`id`, `title`, `body`, `updated_at`) are present and unchanged.

## Running Tests

Execute the test suite with:

```bash
./run_tests
```

This runs all tests in `tests/` and validates:
- ETag computation is deterministic
- Conditional requests work correctly
- Cache status headers are present
- Backward compatibility is preserved
- 304 responses never include a body

## Architecture

- **server.py**: HTTP handler for `GET /api/articles/<id>`
- **cache_utils.py**: ETag computation and conditional request evaluation
- **tests/test_etag_cache.py**: Comprehensive test suite

## Documentation

For detailed information about ETag computation and design, see [docs/etag_design.md](docs/etag_design.md).
