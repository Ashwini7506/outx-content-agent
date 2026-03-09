"""
Agent: Data Analyzer + Action Planner

Runs every Saturday at 12pm via APScheduler.

Responsibilities:
  1. Pull all Posted posts for the current week from Notion calendar
  2. Extract engagement data from each published URL via HTTP
  3. Fall back to Apify for Twitter URLs that block HTTP
  4. Call generate_weekly_report skill with all extracted data
  5. Write the report to Notion weekly reports DB (inside the page)
  6. Email the report to the founder
"""

import json
import logging
import os
import re
from datetime import date, timedelta
from typing import Optional, List

import requests
from bs4 import BeautifulSoup

from skills_runner import run_skill
from notion.calendar import get_published_posts_for_week, extract_entry
from notion.reports import create_weekly_report, get_report_for_week
from utils.slack import notify as slack_notify

logger = logging.getLogger(__name__)

_HTTP_TIMEOUT = 15  # seconds per URL

# Resend/email config
FOUNDER_EMAIL = os.getenv("FOUNDER_EMAIL", "")

# Apify — used for Twitter extraction when HTTP is blocked
APIFY_TOKEN   = os.getenv("APIFY_API_TOKEN", "")
APIFY_ACTOR   = "apidojo/tweet-scraper"


def _get_week_range(target_date: date) -> tuple[date, date]:
    """Return (Monday, Sunday) for the week containing target_date."""
    monday = target_date - timedelta(days=target_date.weekday())
    sunday = monday + timedelta(days=6)
    return monday, sunday


def run(target_date: Optional[date] = None) -> None:
    """
    Entry point called by the scheduler every Saturday.
    """
    if target_date is None:
        target_date = date.today()

    monday, sunday = _get_week_range(target_date)

    logger.info("=== Data Analyzer — %s to %s ===", monday, sunday)
    slack_notify(f"📊 Data Analyzer started for {monday.strftime('%B %d')} - {sunday.strftime('%B %d')}...")

    # Guard: don't regenerate if report already exists
    existing = get_report_for_week(target_date)
    if existing:
        logger.info("Report for this week already exists — skipping.")
        return

    # ── Step 1: Get published posts from Notion ────────────────────────────────
    raw_pages = get_published_posts_for_week(monday, sunday)
    if not raw_pages:
        logger.warning("No published posts found for %s to %s.", monday, sunday)
        return

    posts = [extract_entry(p) for p in raw_pages]
    posts_published = len(posts)

    # ── Step 2: Extract engagement data per URL ────────────────────────────────
    week_data = []
    for post in posts:
        url      = post.get("published_url", "")
        platform = post.get("platform", "")

        if not url:
            logger.warning("No URL for post: %s — skipping extraction.", post.get("title"))
            continue

        extracted = _extract_engagement(url, platform, post)
        week_data.append(extracted)

    # ── Step 3: Get previous week's data for comparison ───────────────────────
    prev_monday = monday - timedelta(days=7)
    prev_sunday = prev_monday + timedelta(days=6)
    prev_week_pages = get_published_posts_for_week(prev_monday, prev_sunday)
    prev_week_data  = [extract_entry(p) for p in prev_week_pages] if prev_week_pages else []

    # ── Step 4: Generate report via Claude ────────────────────────────────────
    report_text = _generate_report(
        week_data=week_data,
        prev_week_data=prev_week_data,
        posts_published=posts_published,
    )

    # ── Step 5: Write report to Notion ────────────────────────────────────────
    report_page = create_weekly_report(
        report_markdown=report_text,
        report_date=target_date,
    )
    notion_url = f"https://notion.so/{report_page['id'].replace('-', '')}"

    # ── Step 6: Notify on Slack ──────────────────────────────────────────────
    from notion.reports import _week_of_month
    week_num = _week_of_month(target_date)
    month_name = target_date.strftime("%B")

    slack_notify(
        f"✅ Week {week_num} {month_name} Report created! "
        f"{posts_published} posts analyzed.\n"
        f"Check it here: {notion_url}"
    )

    logger.info("=== Data Analyzer complete for Week %d %s ===", week_num, month_name)


# ── Engagement extraction ─────────────────────────────────────────────────────

def _extract_engagement(url: str, platform: str, post_meta: dict) -> dict:
    """
    Try to extract engagement metrics from a published URL via HTTP.
    Falls back to Apify for Twitter.
    """
    result = {
        "platform":         platform,
        "url":              url,
        "content_summary":  post_meta.get("title", ""),
        "metrics":          {},
        "comments_raw":     "",
        "extraction_status": "failed",
    }

    if "twitter.com" in url or "x.com" in url:
        result = _extract_twitter(url, result)
    else:
        result = _extract_http(url, platform, result)

    return result


def _extract_http(url: str, platform: str, result: dict) -> dict:
    """Generic HTTP extraction via requests + BeautifulSoup."""
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
            )
        }
        response = requests.get(url, headers=headers, timeout=_HTTP_TIMEOUT)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        metrics, comments = _parse_by_platform(soup, platform, url)
        result["metrics"]          = metrics
        result["comments_raw"]     = comments
        result["extraction_status"] = "success"

    except requests.exceptions.Timeout:
        logger.warning("HTTP timeout for URL: %s", url)
        result["extraction_status"] = "failed"
    except Exception as exc:
        logger.warning("HTTP extraction failed for %s: %s", url, exc)
        result["extraction_status"] = "failed"

    return result


def _extract_twitter(url: str, result: dict) -> dict:
    """
    Attempt Twitter extraction via Apify.
    If APIFY_TOKEN is not set, mark as unavailable.
    """
    if not APIFY_TOKEN:
        logger.warning("APIFY_API_TOKEN not set — Twitter data unavailable for %s", url)
        result["extraction_status"] = "failed"
        result["metrics"] = {"note": "Twitter extraction unavailable — set APIFY_API_TOKEN"}
        return result

    try:
        tweet_id = _extract_tweet_id(url)
        if not tweet_id:
            result["extraction_status"] = "failed"
            return result

        apify_url = (
            f"https://api.apify.com/v2/acts/{APIFY_ACTOR}/run-sync-get-dataset-items"
            f"?token={APIFY_TOKEN}"
        )
        payload = {"tweetIDs": [tweet_id], "maxItems": 1}
        resp = requests.post(apify_url, json=payload, timeout=60)
        resp.raise_for_status()
        items = resp.json()

        if items:
            tweet = items[0]
            result["metrics"] = {
                "likes":    tweet.get("likeCount", 0),
                "replies":  tweet.get("replyCount", 0),
                "reposts":  tweet.get("retweetCount", 0),
                "views":    tweet.get("viewCount", 0),
                "bookmarks": tweet.get("bookmarkCount", 0),
            }
            result["comments_raw"]     = ""
            result["extraction_status"] = "twitter_apify"
        else:
            result["extraction_status"] = "failed"

    except Exception as exc:
        logger.warning("Apify extraction failed for %s: %s", url, exc)
        result["extraction_status"] = "failed"

    return result


def _parse_by_platform(soup: BeautifulSoup, platform: str, url: str) -> tuple[dict, str]:
    """
    Platform-specific HTML parsing to extract engagement metrics and comments.
    Returns (metrics_dict, comments_text).
    """
    metrics  = {}
    comments = ""

    if platform == "linkedin":
        ld = soup.find("script", {"type": "application/ld+json"})
        if ld:
            try:
                data = json.loads(ld.string or "{}")
                metrics["reactions"] = data.get("interactionStatistic", {}).get("userInteractionCount", 0)
            except Exception:
                pass
        reaction_el = soup.find(class_=re.compile(r"social-count|reaction-count|likes-count", re.I))
        if reaction_el and not metrics.get("reactions"):
            metrics["reactions"] = _parse_number(reaction_el.get_text())

    elif platform == "reddit":
        score_el = soup.find(attrs={"data-testid": re.compile(r"vote|score", re.I)})
        if score_el:
            metrics["upvotes"] = _parse_number(score_el.get_text())
        comment_els = soup.find_all(attrs={"data-testid": re.compile(r"comment", re.I)})
        comments = " | ".join(el.get_text(separator=" ", strip=True) for el in comment_els[:20])

    elif platform == "substack":
        like_el = soup.find(class_=re.compile(r"like-count|post-like", re.I))
        if like_el:
            metrics["likes"] = _parse_number(like_el.get_text())
        comment_els = soup.find_all(class_=re.compile(r"comment-body|comment-content", re.I))
        comments = " | ".join(el.get_text(separator=" ", strip=True) for el in comment_els[:15])

    elif platform == "blog":
        metrics = {"note": "Blog analytics not publicly visible"}

    return metrics, comments[:3000]


# ── Report generation ─────────────────────────────────────────────────────────

def _generate_report(
    week_data: list[dict],
    prev_week_data: list[dict],
    posts_published: int,
) -> str:
    """Call the generate_weekly_report skill and return the report text."""
    variables = {
        "WEEK_DATA":             week_data,
        "PREVIOUS_WEEK_DATA":    prev_week_data,
        "TOTAL_POSTS_PUBLISHED": str(posts_published),
    }
    return run_skill("generate_weekly_report", variables)


# ── Helpers ────────────────────────────────────────────────────────────────────

def _parse_number(text: str) -> int:
    """Parse a number like '1,234' or '4.5K' from text."""
    text = text.strip().replace(",", "").upper()
    if "K" in text:
        try:
            return int(float(text.replace("K", "")) * 1000)
        except ValueError:
            pass
    try:
        return int(re.search(r"\d+", text).group())
    except (AttributeError, ValueError):
        return 0


def _extract_tweet_id(url: str) -> Optional[str]:
    """Extract tweet ID from a Twitter/X URL."""
    match = re.search(r"/status/(\d+)", url)
    return match.group(1) if match else None
