"""
Agent: Content Calendar Owner

Runs daily at 12pm via APScheduler.

Responsibilities:
  1. Determine what content to create today (calls generate_content_calendar skill)
  2. For each task, call the appropriate write_* skill to generate the content
  3. Write completed content into the Notion content calendar as page blocks
"""

import json
import logging
from datetime import date
from typing import Optional

from skills_runner import run_skill
from notion.calendar import (
    create_entry, update_status, update_content_body,
    get_pending_seo_tasks, extract_seo_task,
    STATUS_DRAFT, STATUS_SCHEDULED,
)
from utils.outx_discovery import get_reddit_threads, format_threads_for_agent
from utils.slack import notify as slack_notify
from config.brand_brief import WEDNESDAY_CADENCE

logger = logging.getLogger(__name__)


# ── Pillar map — used internally for content generation, not stored in Notion ─
PILLARS = [
    "LinkedIn Intent Signals & Social Listening",
    "LinkedIn Personal Branding & Growth Automation",
    "LinkedIn Data Extraction & Lead Enrichment",
    "LinkedIn Automation Safety & Compliance",
    "LinkedIn Strategy for B2B Growth",
]


def run(target_date: Optional[date] = None) -> None:
    """
    Entry point called by the scheduler.
    Pass target_date for manual runs (defaults to today).
    """
    if target_date is None:
        target_date = date.today()

    day_name   = target_date.strftime("%A").lower()   # "monday", "tuesday", etc.
    iso_week   = target_date.isocalendar()[1]
    week_parity = "odd" if iso_week % 2 == 1 else "even"

    logger.info("=== Content Calendar Owner — %s (Week %d, %s) ===", target_date, iso_week, week_parity)
    slack_notify(f"🚀 Content Agent started for {target_date.strftime('%A, %B %d')}...")

    # ── SEO Handoff: execute any pending SEO tasks first ─────────────────────
    _execute_seo_tasks(iso_week)

    # Skip days with no content
    if day_name in ("saturday", "sunday"):
        logger.info("No content scheduled on %s.", day_name)
        return

    # ── Step 1: Get last week's report summary ────────────────────────────────
    last_week_report = _get_last_week_summary(target_date)

    # ── Step 2: Determine today's tasks via generate_content_calendar skill ───
    tasks = _plan_todays_tasks(target_date, iso_week, last_week_report)
    if not tasks:
        logger.warning("No tasks generated for %s.", target_date)
        return

    logger.info("Tasks planned: %d", len(tasks))

    # ── Step 3: Generate content for each task ────────────────────────────────
    for task in tasks:
        try:
            _execute_task(task, target_date, iso_week)
        except Exception as exc:
            logger.error("Task failed [%s]: %s", task.get("content_type"), exc, exc_info=True)


# ── Task planning ─────────────────────────────────────────────────────────────

def _plan_todays_tasks(target_date: date, iso_week: int, last_week_report: str) -> list[dict]:
    """Call the generate_content_calendar skill and parse the JSON task list."""
    today_str = target_date.strftime("%A, %Y-%m-%d")

    variables = {
        "TODAY":          today_str,
        "WEEK_NUMBER":    str(iso_week),
        "LAST_WEEK_REPORT": last_week_report or "No data available — first week of tracking.",
        "TRENDING_TOPICS": "LinkedIn AI prospecting, intent signals, outreach automation",
    }

    raw = run_skill("generate_content_calendar", variables)

    # Extract JSON array from the response
    try:
        # Strip any markdown code fences if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = "\n".join(cleaned.split("\n")[1:])
            cleaned = cleaned.rsplit("```", 1)[0].strip()
        tasks = json.loads(cleaned)
        return tasks if isinstance(tasks, list) else []
    except json.JSONDecodeError as exc:
        logger.error("Could not parse task JSON from generate_content_calendar: %s\n%s", exc, raw)
        return []


# ── Task execution ─────────────────────────────────────────────────────────────

def _execute_task(task: dict, target_date: date, iso_week: int) -> None:
    """Route a single content task to the right skill and persist to Notion."""
    content_type = task.get("content_type", "")
    topic        = task.get("topic", "")
    keyword      = task.get("keyword", "")
    persona      = task.get("persona", "hunter")
    account      = task.get("account", "brand")
    platform     = task.get("platform", "")

    logger.info("Generating: %s | %s | %s", content_type, platform, topic[:60])

    # ── LinkedIn short post ───────────────────────────────────────────────────
    if content_type == "linkedin_post":
        content = run_skill("write_linkedin_post", {
            "TOPIC":            topic,
            "KEYWORD":          keyword,
            "PERSONA":          persona,
            "WEEK_NUMBER":      str(iso_week),
            "PLAYBOOK_NAME":    "[PLAYBOOK_NAME]",
            "COMMENT_KEYWORD":  "[COMMENT_KEYWORD]",
        })
        _save_to_calendar(content=content, date_=target_date, platform="linkedin")

    # ── LinkedIn Pulse ────────────────────────────────────────────────────────
    elif content_type == "linkedin_pulse":
        content = run_skill("write_blog_article", {
            "FORMAT":              "linkedin_pulse",
            "KEYWORD":             keyword,
            "TOPIC":               topic,
            "PERSONA":             persona,
            "SECONDARY_KEYWORDS":  "",
        })
        _save_to_calendar(content=content, date_=target_date, platform="linkedin")

    # ── Blog article ──────────────────────────────────────────────────────────
    elif content_type == "blog":
        content = run_skill("write_blog_article", {
            "FORMAT":              "blog",
            "KEYWORD":             keyword,
            "TOPIC":               topic,
            "PERSONA":             persona,
            "SECONDARY_KEYWORDS":  "",
        })
        _save_to_calendar(content=content, date_=target_date, platform="blog")

    # ── Newsletter + YT script ────────────────────────────────────────────────
    elif content_type == "newsletter":
        content = run_skill("write_newsletter", {
            "TOPIC":        topic,
            "USE_CASE":     keyword,
            "WEEK_NUMBER":  str(iso_week),
            "PERSONA":      persona,
            "VIDEO_LENGTH": "short",
        })
        _save_to_calendar(content=content, date_=target_date, platform="substack")

    # ── Twitter post ──────────────────────────────────────────────────────────
    elif content_type in ("twitter_post", "twitter_brand_post"):
        content = run_skill("write_twitter_post", {
            "TOPIC":    topic,
            "KEYWORD":  keyword,
            "PERSONA":  persona,
            "ACCOUNT":  account,
        })
        _save_to_calendar(content=content, date_=target_date, platform="twitter")

    # ── Reddit post ───────────────────────────────────────────────────────────
    elif content_type == "reddit_post":
        content = run_skill("write_reddit_post", {
            "TOPIC":          topic,
            "TARGET_KEYWORD": keyword,
            "PERSONA":        persona,
            "ACCOUNT":        account,
            "WEEK_NUMBER":    str(iso_week),
        })
        _save_to_calendar(content=content, date_=target_date, platform="reddit")

    # ── Reddit comments (10 per batch) ────────────────────────────────────────
    elif content_type == "reddit_comments":
        _generate_reddit_comments(
            topic=topic, keyword=keyword, persona=persona,
            account=account, target_date=target_date, iso_week=iso_week,
        )

    else:
        logger.warning("Unknown content_type: %s — skipping.", content_type)


def _generate_reddit_comments(
    topic: str,
    keyword: str,
    persona: str,
    account: str,
    target_date: date,
    iso_week: int,
) -> None:
    """Fetch 10 Reddit threads and generate one comment per thread."""
    threads = get_reddit_threads(
        keywords=[keyword, topic[:50]],
        limit=10,
    )
    thread_context = format_threads_for_agent(threads)

    content = run_skill("write_reddit_comment", {
        "TOPIC":          topic,
        "KEYWORD":        keyword,
        "PERSONA":        persona,
        "ACCOUNT":        account,
        "WEEK_NUMBER":    str(iso_week),
        "THREAD_CONTEXT": thread_context,
    })

    _save_to_calendar(content=content, date_=target_date, platform="reddit")


# ── Helpers ────────────────────────────────────────────────────────────────────

def _save_to_calendar(content: str, date_: date, platform: str) -> None:
    """Persist a generated content item to the Notion calendar."""
    try:
        page = create_entry(
            scheduled_date=date_,
            platform=platform,
            content_body=content,
            status=STATUS_DRAFT,
        )
        page_id = page["id"].replace("-", "")
        notion_url = f"https://notion.so/{page_id}"
        logger.info("Saved to calendar: %s Post - %s", platform.capitalize(), date_)
        slack_notify(f"✅ {platform.capitalize()} Post created for {date_.strftime('%B %d')}! Check it here: {notion_url}")
    except Exception as exc:
        logger.error("Failed to save calendar entry [%s]: %s", platform, exc)
        slack_notify(f"❌ Failed to create {platform} post: {exc}")


def _execute_seo_tasks(iso_week: int) -> None:
    """
    Check Notion for pending SEO Agent tasks and generate content for each.
    SEO agent writes the keyword + brief. Content agent writes the content body
    and marks the row Scheduled.
    """
    pending = get_pending_seo_tasks()
    if not pending:
        return

    logger.info("Processing %d pending SEO task(s).", len(pending))
    slack_notify(f"📋 Found {len(pending)} SEO task(s) to execute.")

    for page in pending:
        task = extract_seo_task(page)
        keyword  = task.get("keyword", "")
        brief    = task.get("brief", "")
        platform = task.get("platform", "blog")
        page_id  = task.get("page_id")

        if not keyword:
            logger.warning("SEO task %s has no keyword — skipping.", page_id)
            continue

        logger.info("Executing SEO task: %s [%s]", keyword, platform)

        try:
            is_improvement = brief.startswith("IMPROVE EXISTING PAGE:")

            if is_improvement:
                # Content agent is improving an existing page — use the brief as full spec
                content = run_skill("write_blog_article", {
                    "FORMAT":             "blog",
                    "KEYWORD":            keyword,
                    "TOPIC":              keyword,
                    "PERSONA":            "hunter",
                    "SECONDARY_KEYWORDS": brief,
                })
                action_label = f"SEO page improvement written: '{keyword}'"
            else:
                # New page — write from scratch
                content = run_skill("write_blog_article", {
                    "FORMAT":             "blog",
                    "KEYWORD":            keyword,
                    "TOPIC":              keyword,
                    "PERSONA":            "hunter",
                    "SECONDARY_KEYWORDS": brief,
                })
                action_label = f"SEO blog written: '{keyword}'"

            update_content_body(page_id, content)
            update_status(page_id, STATUS_SCHEDULED)
            slack_notify(f"✅ {action_label} — ready for review.")
            logger.info("SEO task done: %s", keyword)

        except Exception as exc:
            logger.error("SEO task failed [%s]: %s", keyword, exc, exc_info=True)
            slack_notify(f"❌ SEO task failed: '{keyword}' — {exc}")


def _pick_pillar(iso_week: int, task_index: int) -> str:
    """Rotate through pillars using week number + task index to avoid repeats."""
    return PILLARS[(iso_week + task_index) % len(PILLARS)]


def _get_last_week_summary(current_date: date) -> str:
    """Fetch last week's report summary from Notion (for context)."""
    try:
        from datetime import timedelta
        from notion.reports import get_report_for_week
        from notion.client import get_block_children

        last_week_date = current_date - timedelta(days=7)
        report_page = get_report_for_week(last_week_date)
        if not report_page:
            return ""

        blocks = get_block_children(report_page["id"])
        # Extract plain text from blocks (just enough for context)
        lines = []
        for block in blocks[:30]:
            bt = block.get("type", "")
            rt = block.get(bt, {}).get("rich_text", [])
            text = "".join(t.get("plain_text", "") for t in rt)
            if text:
                lines.append(text)

        return "\n".join(lines)
    except Exception as exc:
        logger.warning("Could not fetch last week's report: %s", exc)
        return ""
