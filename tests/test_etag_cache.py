"""Tests for ETag-based caching and conditional GET support.

This test suite validates the ETag computation, conditional request evaluation,
and backward compatibility for the GET /api/articles/<id> endpoint.
"""

import pytest
from server import get_article
from cache_utils import compute_article_etag, classify_cache_status, evaluate_conditional_request


class TestETagComputation:
    """Test ETag computation logic."""

    def test_etag_includes_relevant_fields(self):
        """ETag should change when id, updated_at, or body changes."""
        article1 = {"id": "1", "title": "Title", "body": "Body", "updated_at": "2024-01-01"}
        article2 = {"id": "2", "title": "Title", "body": "Body", "updated_at": "2024-01-01"}
        article3 = {"id": "1", "title": "Title", "body": "Body", "updated_at": "2024-01-02"}
        article4 = {"id": "1", "title": "Title", "body": "New Body", "updated_at": "2024-01-01"}

        etag1 = compute_article_etag(article1)
        etag2 = compute_article_etag(article2)
        etag3 = compute_article_etag(article3)
        etag4 = compute_article_etag(article4)

        assert etag1 != etag2
        assert etag1 != etag3
        assert etag1 != etag4
        assert etag2 != etag3  # Different ids

    def test_etag_is_deterministic(self):
        """ETag computation should be deterministic for the same input."""
        article = {"id": "1", "title": "Title", "body": "Body", "updated_at": "2024-01-01"}
        etag1 = compute_article_etag(article)
        etag2 = compute_article_etag(article)
        assert etag1 == etag2

    def test_etag_format(self):
        """ETag should be in strong format with quotes."""
        article = {"id": "1", "body": "Body", "updated_at": "2024-01-01"}
        etag = compute_article_etag(article)
        assert etag.startswith('"')
        assert etag.endswith('"')


class TestCacheStatusClassification:
    """Test cache status classification."""

    def test_hit_for_304(self):
        assert classify_cache_status(304) == "hit"

    def test_miss_for_200(self):
        assert classify_cache_status(200) == "miss"

    def test_miss_for_other_codes(self):
        assert classify_cache_status(404) == "miss"
        assert classify_cache_status(500) == "miss"


class TestConditionalRequestEvaluation:
    """Test conditional request evaluation."""

    def test_cache_miss_no_if_none_match(self):
        """No If-None-Match header should result in cache miss."""
        article = {"id": "1", "title": "Title", "body": "Body", "updated_at": "2024-01-01"}
        response = evaluate_conditional_request(article, None)

        assert response["status_code"] == 200
        assert "body" in response
        assert response["body"] == article
        assert response["cache_status"] == "miss"
        assert "ETag" in response["headers"]
        assert response["headers"]["X-Cache-Status"] == "MISS"
        assert response["headers"]["Content-Type"] == "application/json"

    def test_cache_hit_matching_etag(self):
        """Matching If-None-Match should result in cache hit."""
        article = {"id": "1", "title": "Title", "body": "Body", "updated_at": "2024-01-01"}
        etag = compute_article_etag(article)
        response = evaluate_conditional_request(article, etag)

        assert response["status_code"] == 304
        assert "body" not in response
        assert response["cache_status"] == "hit"
        assert response["headers"]["ETag"] == etag
        assert response["headers"]["X-Cache-Status"] == "HIT"
        assert "Content-Type" not in response["headers"]

    def test_cache_miss_non_matching_etag(self):
        """Non-matching If-None-Match should result in cache miss."""
        article = {"id": "1", "title": "Title", "body": "Body", "updated_at": "2024-01-01"}
        response = evaluate_conditional_request(article, '"non-matching-etag"')

        assert response["status_code"] == 200
        assert "body" in response
        assert response["body"] == article
        assert response["cache_status"] == "miss"
        assert "ETag" in response["headers"]
        assert response["headers"]["X-Cache-Status"] == "MISS"


class TestArticleEndpoint:
    """Test the get_article endpoint."""

    def test_legacy_client_no_headers(self):
        """Legacy clients without headers should get 200 with full body."""
        response = get_article("1")

        assert response["status_code"] == 200
        assert "body" in response
        assert response["body"]["id"] == "1"
        assert response["cache_status"] == "miss"
        assert "ETag" in response["headers"]
        assert response["headers"]["X-Cache-Status"] == "MISS"

    def test_conditional_hit(self):
        """Conditional request with matching ETag should get 304."""
        # First request to get the ETag
        response1 = get_article("1")
        etag = response1["headers"]["ETag"]

        # Second request with If-None-Match
        response2 = get_article("1", etag)

        assert response2["status_code"] == 304
        assert "body" not in response2
        assert response2["cache_status"] == "hit"
        assert response2["headers"]["ETag"] == etag
        assert response2["headers"]["X-Cache-Status"] == "HIT"

    def test_conditional_miss(self):
        """Conditional request with non-matching ETag should get 200."""
        response = get_article("1", '"old-etag"')

        assert response["status_code"] == 200
        assert "body" in response
        assert response["cache_status"] == "miss"
        assert "ETag" in response["headers"]
        assert response["headers"]["X-Cache-Status"] == "MISS"