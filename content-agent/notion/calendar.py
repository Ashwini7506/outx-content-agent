"""
Notion: Content Calendar operations.

The content calendar database has these properties (as set up in Notion):
  - Day (title)           : day name — used as the row title
  - date (date)           : scheduled date
  - Title (select)        : auto-generated label e.g. "LinkedIn Post - March 10"
  - Platform (rich_text)  : linkedin / twitter / reddit / substack / blog
  - Status (status)       : Draft / Scheduled / Posted
  - Published URL (url)   : filled in after posting

Content body is written as blocks inside the page itself.
"""

import logging
from datetime import date
from typing import Optional

from notion.client import (
    create_page,
    update_page,
    query_database,
    append_block_children,
    markdown_to_blocks,
)
from config.settings import NOTION_CONTENT_CALENDAR_DB

logger = logging.getLogger(__name__)


# ── Status constants ────────────────────────────────────────────────────────────
STATUS_DRAFT     = "Draft"
STATUS_SCHEDULED = "Scheduled"
STATUS_POSTED    = "Posted"


# ── Write ───────────────────────────────────────────────────────────────────────

def create_entry(
    scheduled_date: date,
    platform: str,
    content_body: str,
    status: str = STATUS_DRAFT,
) -> dict:
    """
    Create a new row in the content calendar database.
    Day (title) = day name, Title (select) = auto-generated label.
    Content body is written as blocks inside the page.
    """
    day_name = scheduled_date.strftime("%A")
    title_label = f"{platform.capitalize()} Post - {scheduled_date.strftime('%B %d')}"

    properties = {
        "Day": {
            "title": [{"type": "text", "text": {"content": day_name}}]
        },
        "date": {
            "date": {"start": scheduled_date.isoformat()}
        },
        "Title": {
            "select": {"name": title_label}
        },
        "Platform": {
            "rich_text": [{"type": "text", "text": {"content": platform}}]
        },
        "Status": {
            "status": {"name": status}
        },
    }

    # Create the page (row) in the DB
    page = create_page(NOTION_CONTENT_CALENDAR_DB, properties)
    page_id = page["id"]

    # Write the full content body as blocks inside the page
    if content_body:
        blocks = markdown_to_blocks(content_body)
        if blocks:
            append_block_children(page_id, blocks)

    logger.info("Created calendar entry: %s [%s]", title_label, platform)
    return page


def update_status(page_id: str, status: str) -> dict:
    """
    Update the Status property of a calendar entry.
    status: Draft | Scheduled | Posted
    """
    return update_page(page_id, {"Status": {"status": {"name": status}}})


def update_url(page_id: str, url: str) -> dict:
    """Write the published URL back to the calendar entry after posting."""
    return update_page(page_id, {"Published URL": {"url": url}})


def update_content_body(page_id: str, content_body: str) -> None:
    """
    Overwrite the page content blocks with new generated copy.
    """
    blocks = markdown_to_blocks(content_body)
    if blocks:
        append_block_children(page_id, blocks)


# ── Read ────────────────────────────────────────────────────────────────────────

def get_pending_seo_tasks() -> list[dict]:
    """
    Return all rows created by the SEO agent that have no content yet.
    These are picked up before the regular calendar run.
    """
    filter_ = {
        "and": [
            {"property": "Source", "select": {"equals": "SEO Agent"}},
            {"property": "Status", "status": {"equals": "Draft"}},
        ]
    }
    pages = query_database(NOTION_CONTENT_CALENDAR_DB, filter_=filter_)
    logger.info("Found %d pending SEO tasks.", len(pages))
    return pages


def extract_seo_task(page: dict) -> dict:
    """Flatten a pending SEO task row into a simple dict."""
    props = page.get("properties", {})

    def _rt(name):
        items = props.get(name, {}).get("rich_text", [])
        return "".join(t.get("plain_text", "") for t in items)

    def _select(name):
        sel = props.get(name, {}).get("select") or {}
        return sel.get("name", "")

    return {
        "page_id":  page["id"],
        "keyword":  _rt("Keyword"),
        "brief":    _rt("Brief"),
        "platform": _rt("Platform"),
        "source":   _select("Source"),
    }


def get_todays_posts(target_date: Optional[date] = None) -> list[dict]:
    """
    Return all content calendar entries scheduled for target_date.
    """
    if target_date is None:
        target_date = date.today()

    date_str = target_date.isoformat()
    filter_ = {
        "property": "date",
        "date": {"equals": date_str}
    }
    pages = query_database(NOTION_CONTENT_CALENDAR_DB, filter_=filter_)
    logger.info("Found %d calendar entries for %s", len(pages), date_str)
    return pages


def get_week_posts(start_date: date, end_date: date) -> list[dict]:
    """
    Return all entries between start_date and end_date (inclusive).
    """
    filter_ = {
        "and": [
            {"property": "date", "date": {"on_or_after": start_date.isoformat()}},
            {"property": "date", "date": {"on_or_before": end_date.isoformat()}},
        ]
    }
    pages = query_database(NOTION_CONTENT_CALENDAR_DB, filter_=filter_)
    logger.info("Found %d entries for %s to %s", len(pages), start_date, end_date)
    return pages


def get_published_posts_for_week(start_date: date, end_date: date) -> list[dict]:
    """
    Return only Posted entries for a given date range.
    """
    pages = get_week_posts(start_date, end_date)
    published = [
        p for p in pages
        if p.get("properties", {}).get("Status", {}).get("status", {}).get("name") == STATUS_POSTED
    ]
    logger.info("%d of %d entries have Status=Posted", len(published), len(pages))
    return published


# ── Normalise ────────────────────────────────────────────────────────────────────

def extract_entry(page: dict) -> dict:
    """
    Flatten a raw Notion page dict into a simple Python dict.
    """
    props = page.get("properties", {})

    def _title(prop_name: str) -> str:
        items = props.get(prop_name, {}).get("title", [])
        return "".join(t.get("plain_text", "") for t in items)

    def _rich_text(prop_name: str) -> str:
        items = props.get(prop_name, {}).get("rich_text", [])
        return "".join(t.get("plain_text", "") for t in items)

    def _select(prop_name: str) -> str:
        sel = props.get(prop_name, {}).get("select") or {}
        return sel.get("name", "")

    def _status(prop_name: str) -> str:
        st = props.get(prop_name, {}).get("status") or {}
        return st.get("name", "")

    def _date(prop_name: str) -> str:
        d = props.get(prop_name, {}).get("date") or {}
        return d.get("start", "")

    def _url(prop_name: str) -> str:
        return props.get(prop_name, {}).get("url") or ""

    return {
        "page_id":       page["id"],
        "day":           _title("Day"),
        "date":          _date("date"),
        "title":         _select("Title"),
        "platform":      _rich_text("Platform"),
        "status":        _status("Status"),
        "published_url": _url("Published URL"),
    }
