"""
Notion output layer for the SEO agent.
Saves all SEO findings as pages in the Notion SEO Tasks database.
Reuses the same Notion client pattern as the content agent.
"""

import logging
from datetime import date
from typing import Optional

import requests

from config.settings import NOTION_API_KEY, NOTION_SEO_TASKS_DB, NOTION_CONTENT_CALENDAR_DB

logger = logging.getLogger(__name__)

NOTION_VERSION = "2022-06-28"
BASE_URL       = "https://api.notion.com/v1"

_HEADERS = {
    "Authorization":  f"Bearer {NOTION_API_KEY}",
    "Notion-Version": NOTION_VERSION,
    "Content-Type":   "application/json",
}


def _create_page(title: str, tag: str, content: str, audit_date: date) -> dict:
    """Create a page in the SEO Tasks Notion DB."""
    blocks = _markdown_to_blocks(content)
    payload = {
        "parent": {"database_id": NOTION_SEO_TASKS_DB},
        "properties": {
            "Name": {
                "title": [{"type": "text", "text": {"content": title}}]
            },
            "Type": {
                "select": {"name": tag}
            },
            "Date": {
                "date": {"start": audit_date.isoformat()}
            },
            "Status": {
                "select": {"name": "Needs Review"}
            },
        },
        "children": blocks[:100],  # Notion limit per request
    }
    response = requests.post(f"{BASE_URL}/pages", headers=_HEADERS, json=payload)
    response.raise_for_status()
    page = response.json()
    logger.info("Notion page created: %s", title)
    return page


def handoff_to_content_agent(keyword: str, brief: str, platform: str, audit_date: date) -> None:
    """
    Write a task into the shared Content Calendar DB for the content agent to pick up.
    Status = Draft, Source = SEO Agent.
    Content agent reads this on its next run and generates the content.
    """
    payload = {
        "parent": {"database_id": NOTION_CONTENT_CALENDAR_DB},
        "properties": {
            "Day": {
                "title": [{"type": "text", "text": {"content": f"SEO: {keyword[:50]}"}}]
            },
            "date": {
                "date": {"start": audit_date.isoformat()}
            },
            "Platform": {
                "rich_text": [{"type": "text", "text": {"content": platform}}]
            },
            "Source": {
                "select": {"name": "SEO Agent"}
            },
            "Status": {
                "status": {"name": "Draft"}
            },
            "Keyword": {
                "rich_text": [{"type": "text", "text": {"content": keyword}}]
            },
            "Brief": {
                "rich_text": [{"type": "text", "text": {"content": brief[:2000]}}]
            },
        }
    }
    response = requests.post(f"{BASE_URL}/pages", headers=_HEADERS, json=payload)
    response.raise_for_status()
    logger.info("Handed off to content agent: %s", keyword)


def handoff_page_improvement(url: str, keyword: str, brief: str, audit_date: date) -> None:
    """
    Hand off a page improvement task to the content agent.
    Type = "Optimize Existing" so the content agent knows not to write from scratch
    but to rewrite/improve based on the brief.
    """
    short_url = url.replace("https://", "").replace("http://", "").rstrip("/")
    payload = {
        "parent": {"database_id": NOTION_CONTENT_CALENDAR_DB},
        "properties": {
            "Day": {
                "title": [{"type": "text", "text": {"content": f"IMPROVE: {short_url[:60]}"}}]
            },
            "date": {
                "date": {"start": audit_date.isoformat()}
            },
            "Platform": {
                "rich_text": [{"type": "text", "text": {"content": "blog"}}]
            },
            "Source": {
                "select": {"name": "SEO Agent"}
            },
            "Status": {
                "status": {"name": "Draft"}
            },
            "Keyword": {
                "rich_text": [{"type": "text", "text": {"content": keyword}}]
            },
            "Brief": {
                "rich_text": [{"type": "text", "text": {"content": f"IMPROVE EXISTING PAGE: {url}\n\n{brief[:1800]}"}}]
            },
        }
    }
    response = requests.post(f"{BASE_URL}/pages", headers=_HEADERS, json=payload)
    response.raise_for_status()
    logger.info("Handed off page improvement to content agent: %s", url)


def save_cannibalization_report(content: str, audit_date: date) -> None:
    title = f"Cannibalization Report — {audit_date.strftime('%Y-%m-%d')}"
    _create_page(title=title, tag="Cannibalization", content=content, audit_date=audit_date)


def save_meta_rewrite(url: str, keyword: str, content: str, audit_date: date) -> None:
    title = f"Meta Rewrite — {keyword}"
    _create_page(title=title, tag="Meta Rewrite", content=content, audit_date=audit_date)


def save_keyword_gap(content: str, audit_date: date) -> None:
    title = f"Keyword Gap Report — {audit_date.strftime('%Y-%m-%d')}"
    _create_page(title=title, tag="Keyword Gap", content=content, audit_date=audit_date)


def save_page_analysis(url: str, content: str, audit_date: date) -> None:
    short_url = url.replace("https://", "").replace("http://", "").rstrip("/")
    title = f"Page Audit — {short_url}"
    _create_page(title=title, tag="Page Analysis", content=content, audit_date=audit_date)


def save_aeo_report(content: str, audit_date: date) -> None:
    title = f"AEO Report — {audit_date.strftime('%Y-%m-%d')}"
    _create_page(title=title, tag="AEO Audit", content=content, audit_date=audit_date)


def save_seo_strategy(content: str, audit_date: date) -> None:
    title = f"SEO Strategy — {audit_date.strftime('%Y-%m-%d')}"
    _create_page(title=title, tag="Strategy", content=content, audit_date=audit_date)


def save_competitor_page(competitor: str, content: str, audit_date: date) -> None:
    title = f"Competitor Page — OutX vs {competitor}"
    _create_page(title=title, tag="Competitor Page", content=content, audit_date=audit_date)


# ── Block builder ──────────────────────────────────────────────────────────────

def _markdown_to_blocks(md: str) -> list[dict]:
    """Lightweight Markdown → Notion blocks. Same pattern as content-agent."""
    blocks = []
    for line in md.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("### "):
            blocks.append(_heading(3, s[4:]))
        elif s.startswith("## "):
            blocks.append(_heading(2, s[3:]))
        elif s.startswith("# "):
            blocks.append(_heading(1, s[2:]))
        elif s in ("---", "—"):
            blocks.append({"object": "block", "type": "divider", "divider": {}})
        elif s.startswith("- ") or s.startswith("* "):
            blocks.append(_bullet(s[2:]))
        else:
            blocks.append(_paragraph(s))
    return blocks


def _rt(text: str) -> dict:
    return {"type": "text", "text": {"content": text}}


def _heading(level: int, text: str) -> dict:
    t = f"heading_{level}"
    return {"object": "block", "type": t, t: {"rich_text": [_rt(text)]}}


def _paragraph(text: str) -> dict:
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [_rt(text)]}}


def _bullet(text: str) -> dict:
    return {"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [_rt(text)]}}
