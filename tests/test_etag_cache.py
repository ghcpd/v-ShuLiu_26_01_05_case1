"""
Tests for ETag / conditional GET behavior.

This file exists because the repository originally lacked explicit unit tests
for the ETag feature. It verifies the public behavior of `get_article`
and helpers in `cache_utils.py` required by the exercise:
- 200 responses include a strong ETag and full JSON body
- 304 responses return no body but include the same ETag
- `X-Cache-Status` and `cache_status` classifications are correct
- Legacy clients (no If-None-Match) continue to receive 200 + same JSON shape
"""

from cache_utils import compute_article_etag, evaluate_conditional_request
from server import get_article


def test_get_article_without_if_none_match_returns_200_and_etag():
    resp = get_article("1")

    assert resp["status_code"] == 200
    assert resp["cache_status"] == "miss"
    assert resp["headers"]["X-Cache-Status"] == "MISS"
    assert "ETag" in resp["headers"]

    body = resp.get("body")
    assert isinstance(body, dict)
    assert set(["id", "title", "body", "updated_at"]) <= set(body.keys())
    assert body["id"] == "1"


def test_if_none_match_matching_etag_returns_304_and_no_body():
    first = get_article("2")
    etag = first["headers"]["ETag"]

    resp = get_article("2", if_none_match=etag)

    assert resp["status_code"] == 304
    assert resp["cache_status"] == "hit"
    assert resp["headers"]["X-Cache-Status"] == "HIT"
    assert resp["headers"]["ETag"] == etag
    assert "body" not in resp


def test_compute_article_etag_is_deterministic_and_depends_on_fields():
    a1 = {"id": "x", "updated_at": "t1", "body": "hello"}
    a2 = {"id": "x", "updated_at": "t1", "body": "hello"}
    a3 = {"id": "x", "updated_at": "t2", "body": "hello"}

    e1 = compute_article_etag(a1)
    e2 = compute_article_etag(a2)
    e3 = compute_article_etag(a3)

    assert e1 == e2
    assert e1 != e3


def test_304_never_includes_json_body_even_if_article_exists():
    # Ensure evaluate_conditional_request follows semantics directly
    article = {"id": "z", "title": "t", "body": "b", "updated_at": "u"}
    etag = compute_article_etag(article)

    res = evaluate_conditional_request(article, etag)
    assert res["status_code"] == 304
    assert "body" not in res
    assert res["headers"]["ETag"] == etag
    assert res["headers"]["X-Cache-Status"] == "HIT"