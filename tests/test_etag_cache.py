"""Test ETag-based caching and conditional GET support.

Tests for GET /api/articles/<id> endpoint with ETag and conditional request support.
"""

import unittest
from server import get_article


class TestETagCaching(unittest.TestCase):
    """Test ETag computation and caching behavior."""

    def test_article_has_etag_header(self):
        """Successful article response must include ETag header."""
        response = get_article("123")
        self.assertEqual(response["status_code"], 200)
        self.assertIn("ETag", response["headers"])
        etag = response["headers"]["ETag"]
        # ETag should be a strong ETag (starts with ")
        self.assertTrue(etag.startswith('"'), f"ETag should be a strong ETag: {etag}")

    def test_etag_deterministic(self):
        """ETag must be deterministic for the same article."""
        response1 = get_article("123")
        response2 = get_article("123")
        etag1 = response1["headers"]["ETag"]
        etag2 = response2["headers"]["ETag"]
        self.assertEqual(etag1, etag2, "ETag must be deterministic")

    def test_different_articles_different_etags(self):
        """Different articles should have different ETags."""
        response1 = get_article("123")
        response2 = get_article("456")
        etag1 = response1["headers"]["ETag"]
        etag2 = response2["headers"]["ETag"]
        self.assertNotEqual(etag1, etag2, "Different articles should have different ETags")

    def test_cache_miss_200_response(self):
        """Cache miss (no If-None-Match) should return 200 with body."""
        response = get_article("123")
        self.assertEqual(response["status_code"], 200)
        self.assertIn("body", response)
        self.assertIn("id", response["body"])
        self.assertIn("title", response["body"])
        self.assertIn("body", response["body"])
        self.assertIn("updated_at", response["body"])

    def test_cache_miss_has_cache_status_header(self):
        """Cache miss (200) should include X-Cache-Status: MISS header."""
        response = get_article("123")
        self.assertEqual(response["status_code"], 200)
        self.assertIn("X-Cache-Status", response["headers"])
        self.assertEqual(response["headers"]["X-Cache-Status"], "MISS")

    def test_conditional_request_match(self):
        """If-None-Match matching ETag should return 304 Not Modified."""
        # First request to get the ETag
        response1 = get_article("123")
        etag = response1["headers"]["ETag"]

        # Second request with If-None-Match matching the ETag
        response2 = get_article("123", if_none_match=etag)
        self.assertEqual(response2["status_code"], 304)
        self.assertNotIn("body", response2, "304 response must not have a body")
        self.assertIn("ETag", response2["headers"])
        self.assertEqual(response2["headers"]["ETag"], etag)

    def test_cache_hit_has_cache_status_header(self):
        """Cache hit (304) should include X-Cache-Status: HIT header."""
        response1 = get_article("123")
        etag = response1["headers"]["ETag"]
        response2 = get_article("123", if_none_match=etag)
        self.assertEqual(response2["status_code"], 304)
        self.assertIn("X-Cache-Status", response2["headers"])
        self.assertEqual(response2["headers"]["X-Cache-Status"], "HIT")

    def test_conditional_request_no_match(self):
        """If-None-Match not matching ETag should return 200 with body."""
        response = get_article("123", if_none_match='"wrong-etag"')
        self.assertEqual(response["status_code"], 200)
        self.assertIn("body", response)
        self.assertIn("ETag", response["headers"])

    def test_backward_compatibility_no_if_none_match(self):
        """Legacy clients without If-None-Match must get unchanged behavior."""
        response = get_article("123")
        # Should be 200 with body
        self.assertEqual(response["status_code"], 200)
        self.assertIn("body", response)
        article = response["body"]
        # JSON schema must include these fields with same types
        self.assertIsInstance(article["id"], str)
        self.assertIsInstance(article["title"], str)
        self.assertIsInstance(article["body"], str)
        self.assertIsInstance(article["updated_at"], str)

    def test_content_type_preserved(self):
        """Content-Type header must be preserved."""
        response = get_article("123")
        self.assertIn("Content-Type", response["headers"])
        self.assertEqual(response["headers"]["Content-Type"], "application/json")

    def test_cache_status_return_value(self):
        """get_article should return cache_status in response."""
        response = get_article("123")
        self.assertIn("cache_status", response)
        self.assertEqual(response["cache_status"], "miss")

        # Test cache hit
        etag = response["headers"]["ETag"]
        response2 = get_article("123", if_none_match=etag)
        self.assertIn("cache_status", response2)
        self.assertEqual(response2["cache_status"], "hit")


if __name__ == "__main__":
    unittest.main()
