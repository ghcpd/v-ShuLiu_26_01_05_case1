# Article API with ETag Caching

This repository provides an HTTP API service for retrieving articles with support for ETag-based caching and conditional GET requests.

## Features

- **ETag Support**: Each article response includes a strong ETag header representing the current version of the article.
- **Conditional GET**: Clients can send `If-None-Match` headers to check if their cached version is still valid.
  - If the ETag matches, the server responds with `304 Not Modified` and no body, saving bandwidth.
  - If the ETag does not match, the server responds with `200 OK` and the full article body.
- **Observability**: Responses include `X-Cache-Status` headers (`HIT` or `MISS`) for monitoring cache performance.
- **Backward Compatibility**: Legacy clients that do not send conditional headers continue to receive `200 OK` responses with unchanged JSON structure.

## Running Tests

To run the test suite:

```bash
./run_tests
```

This is a backward-compatible improvement; existing clients do not need any changes.