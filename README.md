ETag / Conditional GET feature

This repository implements ETag-based caching and conditional GET support for
GET /api/articles/<id> in a backward-compatible way. Legacy clients that do
not send If-None-Match continue to receive 200 OK with the same JSON
schema. New clients can supply If-None-Match to receive 304 Not Modified
responses when appropriate.

Run tests:

./run_tests

This is a backward-compatible improvement; no client changes are required to
benefit from the service.
