# Tests for ETag / conditional GET behavior
# This file exists to validate that GET /api/articles/<id> returns correct
# ETag, X-Cache-Status and cache_status values and that conditional
# requests (If-None-Match) return 304 with no body when appropriate.

from server import get_article
from cache_utils import compute_article_etag


def test_cache_miss_without_if_none_match():
    resp = get_article("article-1")

    assert resp["status_code"] == 200
    assert resp["cache_status"] == "miss"

    headers = resp.get("headers", {})
    assert headers.get("Content-Type") == "application/json"
    assert headers.get("X-Cache-Status") == "MISS"

    etag = headers.get("ETag")
    assert isinstance(etag, str)
    assert etag.startswith('"') and etag.endswith('"')

    body = resp.get("body")
    assert isinstance(body, dict)
    assert body["id"] == "article-1"
    assert isinstance(body["title"], str)
    assert isinstance(body["body"], str)
    assert isinstance(body["updated_at"], str)


def test_cache_hit_with_matching_if_none_match():
    # First, get the article to read its ETag
    resp1 = get_article("article-2")
    etag = resp1["headers"]["ETag"]

    # Now request with If-None-Match matching the current ETag
    resp2 = get_article("article-2", if_none_match=etag)

    assert resp2["status_code"] == 304
    assert resp2["cache_status"] == "hit"

    headers = resp2.get("headers", {})
    assert headers.get("ETag") == etag
    assert headers.get("X-Cache-Status") == "HIT"

    # 304 responses must not include a body
    assert "body" not in resp2


def test_compute_etag_is_deterministic_and_sensitive():
    a1 = {"id": "x", "updated_at": "t1", "body": "hello"}
    a2 = {"id": "x", "updated_at": "t1", "body": "hello"}
    a3 = {"id": "x", "updated_at": "t2", "body": "hello"}

    etag1 = compute_article_etag(a1)
    etag2 = compute_article_etag(a2)
    etag3 = compute_article_etag(a3)

    assert etag1 == etag2
    assert etag1 != etag3
