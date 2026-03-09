"""
Notion: Weekly report operations.

The weekly report is written to NOTION_WEEKLY_REPORTS_DB as a database page.
Each row = one week's report. The page body contains the full formatted report.

Report database properties (as set up in Notion):
  - Week Number (title)   : "Week 2 March Report"
  - Month (date)          : date representing the month
  - Report (rich_text)    : short summary or label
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
    callout,
    divider,
)
from config.settings import NOTION_WEEKLY_REPORTS_DB

logger = logging.getLogger(__name__)


def _week_of_month(d: date) -> int:
    """Return which week of the month a date falls in (1-5)."""
    return (d.day - 1) // 7 + 1


def create_weekly_report(
    report_markdown: str,
    report_date: date,
) -> dict:
    """
    Write the Data Analyzer's weekly report to the Notion reports database.
    Report content is written as blocks inside the page.
    """
    week_num = _week_of_month(report_date)
    month_name = report_date.strftime("%B")
    title = f"Week {week_num} {month_name} Report"

    properties = {
        "Week Number": {
            "title": [{"type": "text", "text": {"content": title}}]
        },
        "Month": {
            "date": {"start": report_date.isoformat()}
        },
        "Report": {
            "rich_text": [{"type": "text", "text": {"content": f"Week {week_num} {month_name} {report_date.year}"}}]
        },
    }

    # Create the row
    page = create_page(NOTION_WEEKLY_REPORTS_DB, properties)
    page_id = page["id"]

    # Build the page body
    blocks = []
    blocks.append(callout(
        f"Week {week_num} {month_name} {report_date.year}",
    ))
    blocks.append(divider())

    # Parse the report markdown into blocks
    report_blocks = markdown_to_blocks(report_markdown)
    blocks.extend(report_blocks)

    append_block_children(page_id, blocks)

    logger.info("Created weekly report: %s", title)
    return page


def get_report_for_week(report_date: date) -> Optional[dict]:
    """
    Return an existing report page for the given week, or None if not found.
    Matches on the Month date falling in the same week-of-month.
    """
    week_num = _week_of_month(report_date)
    month_name = report_date.strftime("%B")
    title = f"Week {week_num} {month_name} Report"

    # Search by title text
    filter_ = {
        "property": "Week Number",
        "title": {"equals": title}
    }
    pages = query_database(NOTION_WEEKLY_REPORTS_DB, filter_=filter_)
    if pages:
        return pages[0]
    return None
