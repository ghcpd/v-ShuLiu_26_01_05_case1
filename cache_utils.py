"""Helpers related to article caching and ETag computation.

This module provides functions to compute ETags for articles and evaluate
conditional GET requests for cache hit/miss scenarios.
"""

from __future__ import annotations

from hashlib import sha256
from typing import Any, Dict


def compute_article_etag(article: Dict[str, Any]) -> str:
    """Compute a deterministic ETag for an article.

    Uses a hash over stable fields (id, updated_at, body) to create
    a strong ETag value. The ETag changes whenever the article content changes.

    Args:
        article: Dictionary with at least id, updated_at, and body fields

    Returns:
        A strong ETag string in the format "\"<sha256_hash>\""
    """

    parts = [
        str(article.get("id", "")),
        str(article.get("updated_at", "")),
        str(article.get("body", "")),
    ]
    payload = "|".join(parts).encode("utf-8")
    digest = sha256(payload).hexdigest()
    # Represent as a strong ETag value, e.g. "\"<hash>\""
    return f'"{digest}"'


def classify_cache_status(status_code: int) -> str:
    """Classify cache status from an HTTP-like status code.

    Maps HTTP status codes to cache classification:
    - "hit" for 304 Not Modified (resource unchanged, not downloaded)
    - "miss" for 200 OK (full body returned, resource downloaded)

    Args:
        status_code: The HTTP status code from the response

    Returns:
        Either "hit" or "miss"
    """

    if status_code == 304:
        return "hit"
    return "miss"


def evaluate_conditional_request(
    article: Dict[str, Any], if_none_match: str | None
) -> Dict[str, Any]:
    """Evaluate a conditional GET request and return appropriate response.

    If the client sends If-None-Match header:
    - If it matches the current article's ETag, return 304 Not Modified with no body
    - If it does not match, return 200 OK with the full article body

    If no If-None-Match header is provided, return 200 OK with the full body.

    Args:
        article: The article data to potentially return
        if_none_match: The ETag value from If-None-Match header, or None

    Returns:
        A response dict with:
        - status_code: 200 or 304
        - headers: Dict with ETag and X-Cache-Status
        - body: Article dict (for 200) or None (for 304)
        - cache_status: "miss" or "hit"
    """

    current_etag = compute_article_etag(article)

    if if_none_match is not None and if_none_match == current_etag:
        # Cache hit: client has current version
        return {
            "status_code": 304,
            "headers": {
                "ETag": current_etag,
                "X-Cache-Status": "HIT",
            },
            "cache_status": "hit",
        }
    else:
        # Cache miss: return full article
        return {
            "status_code": 200,
            "headers": {
                "Content-Type": "application/json",
                "ETag": current_etag,
                "X-Cache-Status": "MISS",
            },
            "body": article,
            "cache_status": "miss",
        }
