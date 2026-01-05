# This test file was added because the original workspace did not include
# `tests/test_etag_cache.py`. It verifies ETag and conditional GET
# behavior required by the feature: strong ETag computation, correct
# 200 vs 304 branching, absence of body on 304, X-Cache-Status header,
# and idempotency of the caching layer.

from __future__ import annotations

from typing import Any, Dict

import re

from cache_utils import compute_article_etag, evaluate_conditional_request
from server import get_article


def sample_article(overrides: Dict[str, Any] | None = None) -> Dict[str, Any]:
    base = {
        "id": "abc",
        "title": "T",
        "body": "B",
        "updated_at": "2024-01-01T00:00:00Z",
    }
    if overrides:
        base.update(overrides)
    return base


def test_compute_article_etag_format_and_determinism():
    a = sample_article()
    etag1 = compute_article_etag(a)
    etag2 = compute_article_etag(a.copy())
    # strong ETag must be quoted and deterministic
    assert etag1 == etag2
    assert re.match(r'^"[0-9a-f]{64}"$', etag1)


def test_200_response_includes_etag_and_preserves_schema():
    resp = get_article("42", if_none_match=None)
    assert resp["status_code"] == 200
    assert "body" in resp and isinstance(resp["body"], dict)
    body = resp["body"]
    # required schema preserved
    assert set(["id", "title", "body", "updated_at"]).issubset(body.keys())
    assert resp["headers"]["Content-Type"] == "application/json"
    assert resp["headers"].get("ETag") == compute_article_etag(body)
    assert resp["headers"].get("X-Cache-Status") == "MISS"
    assert resp["cache_status"] == "miss"


def test_conditional_get_with_matching_etag_returns_304_and_no_body():
    first = get_article("x", if_none_match=None)
    etag = first["headers"]["ETag"]

    hit = get_article("x", if_none_match=etag)
    assert hit["status_code"] == 304
    assert "body" not in hit
    assert hit["headers"]["ETag"] == etag
    assert hit["headers"]["X-Cache-Status"] == "HIT"
    assert hit["cache_status"] == "hit"


def test_etag_changes_when_body_changes():
    a = sample_article()
    b = sample_article({"body": "different"})
    assert compute_article_etag(a) != compute_article_etag(b)


def test_evaluate_conditional_request_is_idempotent():
    article = sample_article({"id": "idemp"})
    etag = compute_article_etag(article)

    r1 = evaluate_conditional_request(article, None)
    r2 = evaluate_conditional_request(article, None)
    assert r1 == r2

    r3 = evaluate_conditional_request(article, etag)
    r4 = evaluate_conditional_request(article, etag)
    assert r3 == r4


def test_304_response_has_no_json_body_key():
    article = sample_article({"id": "nobody"})
    etag = compute_article_etag(article)
    resp = evaluate_conditional_request(article, etag)
    assert resp["status_code"] == 304
    # explicit: the response must not include a JSON body
    assert "body" not in resp
