"""
Utility: OutX Reddit Discovery API client.

Calls the OutX.ai API to surface relevant Reddit threads for the brand
to comment on. Returns a structured list of threads with context.

API contract (assumed — update once endpoint is confirmed):
  GET {OUTX_API_BASE_URL}/reddit/discover
  Headers: X-API-Key: {OUTX_API_KEY}
  Params:
    keywords  : comma-separated topic keywords
    subreddits: comma-separated target subreddits (optional filter)
    limit     : number of threads to return (default 10)

Response (expected JSON):
  {
    "threads": [
      {
        "url": "https://reddit.com/r/...",
        "title": "...",
        "subreddit": "r/...",
        "body_preview": "...",    # first 300 chars of post body
        "top_comment": "...",     # most upvoted comment text
        "upvotes": 42,
        "comment_count": 18,
        "posted_at": "2024-01-15T10:30:00Z"
      }
    ]
  }

If the API is unavailable or returns an error, falls back to an empty list
and logs a warning — the agent handles the no-threads case gracefully.
"""

import logging
from typing import Optional

import requests

from config.settings import OUTX_API_KEY, OUTX_API_BASE_URL

logger = logging.getLogger(__name__)

_TIMEOUT = 10  # seconds

# Target subreddits for OutX content
DEFAULT_SUBREDDITS = [
    "b2bmarketing",
    "AskMarketing",
    "leadgeneration",
    "SocialMediaMarketing",
    "SEO_Digital_Marketing",
]


def get_reddit_threads(
    keywords: list[str],
    subreddits: Optional[list[str]] = None,
    limit: int = 10,
) -> list[dict]:
    """
    Fetch relevant Reddit threads from the OutX Discovery API.

    keywords  : topic keywords to match against (e.g. ["linkedin outreach", "cold DMs"])
    subreddits: filter to specific subreddits. Defaults to DEFAULT_SUBREDDITS.
    limit     : max threads to return (the agent will use all of them for comment batches)

    Returns a list of thread dicts. Empty list on failure.
    """
    if not OUTX_API_KEY:
        logger.warning("OUTX_API_KEY not set — cannot call Reddit Discovery API.")
        return []

    target_subreddits = subreddits or DEFAULT_SUBREDDITS

    params = {
        "keywords":   ",".join(keywords),
        "subreddits": ",".join(target_subreddits),
        "limit":      limit,
    }
    headers = {
        "X-API-Key": OUTX_API_KEY,
        "Accept":    "application/json",
    }

    try:
        response = requests.get(
            f"{OUTX_API_BASE_URL}/reddit/discover",
            params=params,
            headers=headers,
            timeout=_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        threads = data.get("threads", [])
        logger.info("OutX Discovery API returned %d Reddit threads.", len(threads))
        return threads

    except requests.exceptions.Timeout:
        logger.warning("OutX Discovery API timed out after %ss.", _TIMEOUT)
    except requests.exceptions.HTTPError as exc:
        logger.warning("OutX Discovery API HTTP error: %s", exc)
    except Exception as exc:
        logger.warning("OutX Discovery API unexpected error: %s", exc)

    return []


def format_threads_for_agent(threads: list[dict]) -> str:
    """
    Convert the thread list into a readable string block to inject into the
    Reddit comment agent's prompt as THREAD_CONTEXT.
    """
    if not threads:
        return "No threads available. Generate contextually appropriate comments for common LinkedIn outreach discussions."

    parts = []
    for i, t in enumerate(threads, 1):
        parts.append(
            f"Thread {i}:\n"
            f"  URL: {t.get('url', '')}\n"
            f"  Subreddit: {t.get('subreddit', '')}\n"
            f"  Title: {t.get('title', '')}\n"
            f"  Post preview: {t.get('body_preview', '')}\n"
            f"  Top comment: {t.get('top_comment', '')}\n"
            f"  Upvotes: {t.get('upvotes', 0)}  |  Comments: {t.get('comment_count', 0)}"
        )

    return "\n\n".join(parts)
