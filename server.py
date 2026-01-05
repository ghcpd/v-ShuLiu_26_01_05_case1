"""HTTP API handler for GET /api/articles/<id> with ETag support.

This module provides an endpoint that supports:
- Standard article retrieval (200 OK with full body)
- Conditional GET via If-None-Match header (304 Not Modified when cached)
- ETag headers for cache validation
- X-Cache-Status headers for observability (HIT/MISS)

All responses are backward-compatible with legacy clients that do not
send If-None-Match headers.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from cache_utils import evaluate_conditional_request


def get_article(article_id: str, if_none_match: Optional[str] = None) -> Dict[str, Any]:
    """Return an article with ETag and conditional GET support.

    Supports standard HTTP conditional requests via the If-None-Match header.
    - If If-None-Match matches the current ETag: returns 304 Not Modified
    - Otherwise: returns 200 OK with full article body and current ETag

    Args:
        article_id: The ID of the article to retrieve
        if_none_match: Optional ETag value from If-None-Match header

    Returns:
        A response dict with:
        - status_code: 200 or 304
        - headers: Dict with Content-Type, ETag, and X-Cache-Status
        - body: Article dict (for 200) or not present (for 304)
        - cache_status: "miss" (200) or "hit" (304)
    """

    # Construct the article data
    article = {
        "id": article_id,
        "title": "Example article",
        "body": "Example body",
        "updated_at": "2024-01-01T00:00:00Z",
    }

    # Evaluate the conditional request and generate response
    response = evaluate_conditional_request(article, if_none_match)

    return response
