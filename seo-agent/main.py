"""
Entry point — OutX SEO Agent.

Runs weekly (Sunday night) via Railway cron.
Can also be triggered manually.

Usage:
  python main.py                  # auto mode — full weekly audit
  python main.py --audit          # force full audit now
  python main.py --gap            # keyword gap only
  python main.py --aeo            # AEO audit only
  python main.py --strategy       # generate SEO strategy report
  python main.py --page <url>     # deep audit a single URL
  python main.py --competitor <name>  # generate OutX vs <competitor> page
"""

import argparse
import logging
import sys

from utils.logger import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="OutX SEO Agent")
    parser.add_argument("--audit",      action="store_true", help="Run full SEO audit")
    parser.add_argument("--gap",        action="store_true", help="Keyword gap analysis only")
    parser.add_argument("--aeo",        action="store_true", help="AEO / LLM visibility audit only")
    parser.add_argument("--strategy",   action="store_true", help="Generate SEO strategy report")
    parser.add_argument("--page",       type=str, default=None, help="Deep audit a single URL")
    parser.add_argument("--competitor", type=str, default=None, help="Generate OutX vs <competitor> page")
    args = parser.parse_args()

    if args.page:
        _run_page_audit(args.page)

    elif args.competitor:
        _run_competitor_page(args.competitor)

    elif args.gap:
        _run_gap_only()

    elif args.aeo:
        _run_aeo_only()

    elif args.strategy:
        _run_strategy()

    else:
        # Default: full weekly audit
        logger.info("Running full SEO audit.")
        from agents.seo_auditor import run
        run()

    logger.info("Done.")


def _run_page_audit(url: str) -> None:
    logger.info("Deep page audit: %s", url)
    from datetime import date
    from api.dataforseo import get_onpage_data
    from skills_runner import run_skill
    from notion import tasks as notion_tasks

    onpage = get_onpage_data(url)
    report = run_skill("page_analysis", {
        "URL":         url,
        "TITLE":       onpage.get("title") or "Not found",
        "DESCRIPTION": onpage.get("description") or "Not found",
        "H1":          ", ".join(onpage.get("h1") or []) or "Not found",
        "WORD_COUNT":  onpage.get("word_count") or "Unknown",
        "STATUS_CODE": onpage.get("status_code") or "Unknown",
        "KEYWORD":     "",
        "POSITION":    "Unknown",
    })
    print(report)
    notion_tasks.save_page_analysis(url=url, content=report, audit_date=date.today())


def _run_competitor_page(competitor: str) -> None:
    logger.info("Generating competitor page: OutX vs %s", competitor)
    from datetime import date
    from skills_runner import run_skill
    from notion import tasks as notion_tasks

    content = run_skill("competitor_pages", {
        "PAGE_TYPE":       "vs_page",
        "OUR_PRODUCT":     "OutX.AI",
        "COMPETITOR":      competitor,
        "COMPETITOR_LIST": [],
        "TARGET_KEYWORD":  f"outx vs {competitor.lower()}",
        "GAP_DATA":        [],
    })
    print(content)
    notion_tasks.save_competitor_page(competitor=competitor, content=content, audit_date=date.today())


def _run_gap_only() -> None:
    logger.info("Running keyword gap analysis only.")
    from datetime import date
    from api.dataforseo import get_ranked_keywords, get_keyword_gap, get_keyword_difficulty, get_keyword_intent
    from config.targets import TARGET_DOMAIN, COMPETITOR_DOMAINS
    from skills_runner import run_skill
    from notion import tasks as notion_tasks

    ranked = get_ranked_keywords(TARGET_DOMAIN, limit=200)
    gaps   = get_keyword_gap(TARGET_DOMAIN, COMPETITOR_DOMAINS[:3], limit=100)

    if gaps:
        kws            = [g["keyword"] for g in gaps[:50]]
        difficulty_map = get_keyword_difficulty(kws)
        intent_map     = get_keyword_intent(kws)
        for gap in gaps:
            gap["difficulty"] = difficulty_map.get(gap["keyword"], 0)
            gap["intent"]     = intent_map.get(gap["keyword"], "unknown")

        report = run_skill("keyword_gap", {
            "TARGET_DOMAIN":   TARGET_DOMAIN,
            "GAP_DATA":        gaps[:50],
            "OUTX_KEYWORDS":   [kw["keyword"] for kw in ranked],
        })
        print(report)
        notion_tasks.save_keyword_gap(content=report, audit_date=date.today())


def _run_aeo_only() -> None:
    logger.info("Running AEO audit only.")
    from datetime import date
    from api.dataforseo import get_llm_mentions
    from config.targets import TARGET_DOMAIN, AEO_KEYWORDS
    from skills_runner import run_skill
    from notion import tasks as notion_tasks

    mentions = [get_llm_mentions(kw) for kw in AEO_KEYWORDS[:5]]
    report   = run_skill("aeo_audit", {
        "KEYWORD_MENTIONS": mentions,
        "TARGET_KEYWORDS":  AEO_KEYWORDS,
        "TARGET_DOMAIN":    TARGET_DOMAIN,
    })
    print(report)
    notion_tasks.save_aeo_report(content=report, audit_date=date.today())


def _run_strategy() -> None:
    logger.info("Generating SEO strategy report.")
    from datetime import date
    from api.dataforseo import get_ranked_keywords, get_competitors, get_keyword_gap
    from config.targets import TARGET_DOMAIN, COMPETITOR_DOMAINS
    from skills_runner import run_skill
    from notion import tasks as notion_tasks

    ranked      = get_ranked_keywords(TARGET_DOMAIN, limit=200)
    competitors = get_competitors(TARGET_DOMAIN, limit=5)
    gaps        = get_keyword_gap(TARGET_DOMAIN, COMPETITOR_DOMAINS[:2], limit=50)

    report = run_skill("seo_strategy", {
        "CURRENT_RANKINGS":  ranked[:50],
        "COMPETITOR_DATA":   competitors,
        "KEYWORD_GAPS":      gaps[:30],
        "AUDIT_DATE":        date.today().isoformat(),
        "TRAFFIC_ESTIMATE":  "5500",
    })
    print(report)
    notion_tasks.save_seo_strategy(content=report, audit_date=date.today())


if __name__ == "__main__":
    main()
