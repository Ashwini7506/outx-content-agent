"""
Notion API client wrapper.
All Notion read/write operations go through here.
"""

import time
import logging
from typing import Any, Optional, List

import requests

from config.settings import NOTION_API_KEY

logger = logging.getLogger(__name__)

NOTION_VERSION = "2022-06-28"
BASE_URL = "https://api.notion.com/v1"

_HEADERS = {
    "Authorization": f"Bearer {NOTION_API_KEY}",
    "Notion-Version": NOTION_VERSION,
    "Content-Type": "application/json",
}

# Notion rate-limits to ~3 req/s — back off and retry on 429
_MAX_RETRIES = 3
_BACKOFF_BASE = 2  # seconds


def _request(method: str, path: str, **kwargs) -> dict:
    url = f"{BASE_URL}{path}"
    for attempt in range(_MAX_RETRIES):
        response = requests.request(method, url, headers=_HEADERS, **kwargs)
        if response.status_code == 429:
            wait = _BACKOFF_BASE ** (attempt + 1)
            logger.warning("Notion rate-limited. Retrying in %ss...", wait)
            time.sleep(wait)
            continue
        response.raise_for_status()
        return response.json()
    raise RuntimeError(f"Notion API request failed after {_MAX_RETRIES} retries: {path}")


# ── Database ───────────────────────────────────────────────────────────────────

def query_database(database_id: str, filter_: Optional[dict] = None, sorts: Optional[list] = None) -> list[dict]:
    """Return all pages from a database, handling pagination automatically."""
    results = []
    payload: dict[str, Any] = {"page_size": 100}
    if filter_:
        payload["filter"] = filter_
    if sorts:
        payload["sorts"] = sorts

    while True:
        data = _request("POST", f"/databases/{database_id}/query", json=payload)
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        payload["start_cursor"] = data["next_cursor"]

    return results


def create_page(database_id: str, properties: dict, children: Optional[list] = None) -> dict:
    """Create a new page (row) in a database."""
    payload: dict[str, Any] = {
        "parent": {"database_id": database_id},
        "properties": properties,
    }
    if children:
        payload["children"] = children
    return _request("POST", "/pages", json=payload)


def update_page(page_id: str, properties: dict) -> dict:
    """Update properties on an existing page."""
    return _request("PATCH", f"/pages/{page_id}", json={"properties": properties})


def get_page(page_id: str) -> dict:
    """Retrieve a single page by ID."""
    return _request("GET", f"/pages/{page_id}")


# ── Page content (blocks) ──────────────────────────────────────────────────────

def get_block_children(block_id: str) -> list[dict]:
    """Return all child blocks of a page or block, handling pagination."""
    results = []
    params: dict[str, Any] = {"page_size": 100}
    while True:
        data = _request("GET", f"/blocks/{block_id}/children", params=params)
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        params["start_cursor"] = data["next_cursor"]
    return results


def append_block_children(block_id: str, children: list[dict]) -> dict:
    """Append block content to a page or block."""
    # Notion accepts max 100 blocks per request — chunk if needed
    for i in range(0, len(children), 100):
        chunk = children[i : i + 100]
        _request("PATCH", f"/blocks/{block_id}/children", json={"children": chunk})
    return {"appended": len(children)}


def create_child_page(parent_id: str, title: str, children: Optional[list] = None) -> dict:
    """Create a standalone page under a parent page (not a database row)."""
    payload: dict[str, Any] = {
        "parent": {"page_id": parent_id},
        "properties": {
            "title": {
                "title": [{"type": "text", "text": {"content": title}}]
            }
        },
    }
    if children:
        payload["children"] = children
    return _request("POST", "/pages", json=payload)


# ── Block builders (helpers to construct Notion block dicts) ───────────────────

def heading1(text: str) -> dict:
    return {"object": "block", "type": "heading_1", "heading_1": {"rich_text": [_rt(text)]}}


def heading2(text: str) -> dict:
    return {"object": "block", "type": "heading_2", "heading_2": {"rich_text": [_rt(text)]}}


def heading3(text: str) -> dict:
    return {"object": "block", "type": "heading_3", "heading_3": {"rich_text": [_rt(text)]}}


def paragraph(text: str) -> dict:
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [_rt(text)] if text else []}}


def divider() -> dict:
    return {"object": "block", "type": "divider", "divider": {}}


def callout(text: str, emoji: str = "📌") -> dict:
    return {
        "object": "block",
        "type": "callout",
        "callout": {
            "rich_text": [_rt(text)],
            "icon": {"type": "emoji", "emoji": emoji},
        },
    }


def code_block(text: str, language: str = "plain text") -> dict:
    return {
        "object": "block",
        "type": "code",
        "code": {
            "rich_text": [_rt(text)],
            "language": language,
        },
    }


def bulleted_list_item(text: str) -> dict:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": [_rt(text)]},
    }


def markdown_to_blocks(md: str) -> list[dict]:
    """
    Lightweight Markdown → Notion blocks converter.
    Handles: H1/H2/H3, `---` dividers, bullet lists, plain paragraphs.
    Good enough for agent-generated content. Does NOT handle nested lists or tables.
    """
    blocks = []
    for line in md.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("### "):
            blocks.append(heading3(stripped[4:]))
        elif stripped.startswith("## "):
            blocks.append(heading2(stripped[3:]))
        elif stripped.startswith("# "):
            blocks.append(heading1(stripped[2:]))
        elif stripped in ("---", "—"):
            blocks.append(divider())
        elif stripped.startswith("- ") or stripped.startswith("* "):
            blocks.append(bulleted_list_item(stripped[2:]))
        else:
            blocks.append(paragraph(stripped))
    return blocks


# ── Internal ───────────────────────────────────────────────────────────────────

def _rt(text: str) -> dict:
    """Build a plain rich_text element."""
    return {"type": "text", "text": {"content": text}}
