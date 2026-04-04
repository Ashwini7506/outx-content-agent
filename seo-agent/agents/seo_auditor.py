"""
Agent: SEO Auditor

Runs weekly. Executes the full SEO audit in 5 phases:
  1. Ranked keywords pull → find underperforming pages (position 4-15)
  2. Meta rewrite → fix titles + descriptions for underperformers
  3. Keyword gap → find what competitors rank for that OutX doesn't
  4. Page analysis → deep audit of top underperforming URLs
  5. AEO audit → check OutX's AI/LLM visibility for target keywords

Each phase saves findings to Notion SEO Tasks DB.
"""

import logging
from datetime import date

from api.dataforseo import (
    get_ranked_keywords,
    get_keyword_gap,
    get_keyword_difficulty,
    get_keyword_intent,
    get_onpage_data,
    get_page_content,
    get_serp_competitors,
    get_llm_mentions,
)
from config.targets import (
    TARGET_DOMAIN,
    COMPETITOR_DOMAINS,
    AEO_KEYWORDS,
    POSITION_MIN,
    POSITION_MAX,
    MIN_SEARCH_VOLUME,
)
from skills_runner import run_skill
from notion import tasks as notion_tasks
from utils.logger import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


def run() -> None:
    audit_date = date.today()
    logger.info("=== SEO Auditor — %s ===", audit_date)

    # ── Phase 1: Pull ranked keywords, find underperformers ──────────────────
    logger.info("Phase 1: Pulling ranked keywords for %s", TARGET_DOMAIN)
    ranked = get_ranked_keywords(TARGET_DOMAIN, limit=200)

    underperforming = [
        kw for kw in ranked
        if kw["position"] is not None
        and POSITION_MIN <= kw["position"] <= POSITION_MAX
        and kw["search_volume"] >= MIN_SEARCH_VOLUME
    ]
    logger.info("Underperforming keywords found: %d", len(underperforming))

    # ── Phase 2: Meta rewrite for each underperforming page ──────────────────
    logger.info("Phase 2: Meta rewrites")
    # Deduplicate by URL — one rewrite per page, not per keyword
    urls_seen: set[str] = set()
    meta_rewrites = []

    for kw in sorted(underperforming, key=lambda x: x["search_volume"], reverse=True)[:10]:
        url = kw.get("url")
        if not url or url in urls_seen:
            continue
        urls_seen.add(url)

        onpage = get_onpage_data(url)
        intent_map = get_keyword_intent([kw["keyword"]])
        intent = intent_map.get(kw["keyword"], "informational")

        rewrite = run_skill("meta_rewrite", {
            "KEYWORD":             kw["keyword"],
            "CURRENT_TITLE":       onpage.get("title") or "Not found",
            "CURRENT_DESCRIPTION": onpage.get("description") or "Not found",
            "POSITION":            kw["position"],
            "SEARCH_VOLUME":       kw["search_volume"],
            "INTENT":              intent,
            "URL":                 url,
        })
        meta_rewrites.append(rewrite)
        notion_tasks.save_meta_rewrite(url=url, keyword=kw["keyword"], content=rewrite, audit_date=audit_date)

    # ── Phase 3: Keyword gap analysis ────────────────────────────────────────
    logger.info("Phase 3: Keyword gap analysis vs %d competitors", len(COMPETITOR_DOMAINS))
    gaps = get_keyword_gap(TARGET_DOMAIN, COMPETITOR_DOMAINS[:3], limit=100)

    if gaps:
        keywords_to_enrich = [g["keyword"] for g in gaps[:50]]
        difficulty_map = get_keyword_difficulty(keywords_to_enrich)
        intent_map     = get_keyword_intent(keywords_to_enrich)

        for gap in gaps:
            kw = gap["keyword"]
            gap["difficulty"] = difficulty_map.get(kw, 0)
            gap["intent"]     = intent_map.get(kw, "unknown")

        gap_report = run_skill("keyword_gap", {
            "TARGET_DOMAIN":   TARGET_DOMAIN,
            "GAP_DATA":        gaps[:50],
            "OUTX_KEYWORDS":   [kw["keyword"] for kw in ranked],
        })
        notion_tasks.save_keyword_gap(content=gap_report, audit_date=audit_date)

        # Hand off HIGH priority "New page" gaps to the content agent
        _handoff_new_pages(gaps, audit_date)

    # ── Phase 4: Deep page analysis + content improvement brief ─────────────
    logger.info("Phase 4: Deep page analysis + content improvement briefs")
    top_urls = list(urls_seen)[:3]

    for url in top_urls:
        onpage   = get_onpage_data(url)
        page_txt = get_page_content(url)

        # Find the best keyword for this URL
        url_keywords = [kw for kw in underperforming if kw.get("url") == url]
        primary_kw   = url_keywords[0] if url_keywords else {}
        keyword      = primary_kw.get("keyword", "")
        position     = primary_kw.get("position", "Unknown")

        # Step 4a: Page analysis (issues list + score)
        page_report = run_skill("page_analysis", {
            "URL":         url,
            "TITLE":       onpage.get("title") or "Not found",
            "DESCRIPTION": onpage.get("description") or "Not found",
            "H1":          ", ".join(onpage.get("h1") or []) or "Not found",
            "WORD_COUNT":  page_txt.get("word_count") or onpage.get("word_count") or "Unknown",
            "STATUS_CODE": onpage.get("status_code") or "Unknown",
            "KEYWORD":     keyword,
            "POSITION":    position,
        })
        notion_tasks.save_page_analysis(url=url, content=page_report, audit_date=audit_date)

        # Step 4b: Fetch SERP competitors + write full improvement brief
        if keyword:
            intent_map   = get_keyword_intent([keyword])
            intent       = intent_map.get(keyword, "informational")
            serp_results = get_serp_competitors(keyword, limit=5)

            improvement_brief = run_skill("content_improvement", {
                "URL":               url,
                "KEYWORD":           keyword,
                "INTENT":            intent,
                "CURRENT_CONTENT":   page_txt.get("plain_text", "")[:3000],  # truncate for LLM
                "CURRENT_WORD_COUNT": page_txt.get("word_count", 0),
                "CURRENT_ISSUES":    page_report,
                "SERP_COMPETITORS":  serp_results,
                "POSITION":          position,
            })

            # Save the brief to Notion SEO Tasks for human review
            notion_tasks.save_page_analysis(
                url=f"IMPROVEMENT BRIEF — {url}",
                content=improvement_brief,
                audit_date=audit_date,
            )

            # Hand off to content agent for execution
            notion_tasks.handoff_page_improvement(
                url=url,
                keyword=keyword,
                brief=improvement_brief,
                audit_date=audit_date,
            )

    # ── Phase 4c: Cannibalization check ──────────────────────────────────────
    logger.info("Phase 4c: Cannibalization check")
    _check_cannibalization(ranked, audit_date)

    # ── Phase 5: AEO audit ────────────────────────────────────────────────────
    logger.info("Phase 5: AEO / LLM visibility audit")
    mention_results = []
    for keyword in AEO_KEYWORDS[:5]:   # limit to 5 to manage API credits
        result = get_llm_mentions(keyword)
        mention_results.append(result)

    aeo_report = run_skill("aeo_audit", {
        "KEYWORD_MENTIONS": mention_results,
        "TARGET_KEYWORDS":  AEO_KEYWORDS,
        "TARGET_DOMAIN":    TARGET_DOMAIN,
    })
    notion_tasks.save_aeo_report(content=aeo_report, audit_date=audit_date)

    logger.info("=== SEO Auditor complete — %s ===", audit_date)


def _check_cannibalization(ranked: list[dict], audit_date) -> None:
    """
    Find keywords where 2+ outx.ai pages are ranking.
    Build a cannibalization map and run the skill to get fix recommendations.
    """
    keyword_to_urls: dict[str, list] = {}
    for kw in ranked:
        keyword = kw.get("keyword", "")
        url     = kw.get("url", "")
        if not keyword or not url:
            continue
        if keyword not in keyword_to_urls:
            keyword_to_urls[keyword] = []
        keyword_to_urls[keyword].append({"url": url, "position": kw.get("position")})

    # Only keep keywords where 2+ different URLs rank
    cannibalized = {
        kw: urls for kw, urls in keyword_to_urls.items()
        if len(set(u["url"] for u in urls)) > 1
    }

    if not cannibalized:
        logger.info("No cannibalization found.")
        return

    logger.info("Cannibalization found for %d keyword(s).", len(cannibalized))

    data = []
    for keyword, urls in list(cannibalized.items())[:20]:
        sorted_urls = sorted(urls, key=lambda x: x.get("position") or 99)
        data.append({
            "keyword":        keyword,
            "page1_url":      sorted_urls[0]["url"],
            "page1_position": sorted_urls[0]["position"],
            "page2_url":      sorted_urls[1]["url"] if len(sorted_urls) > 1 else "",
            "page2_position": sorted_urls[1]["position"] if len(sorted_urls) > 1 else "",
        })

    report = run_skill("cannibalization_check", {"CANNIBALIZATION_DATA": data})
    notion_tasks.save_cannibalization_report(content=report, audit_date=audit_date)


def _handoff_new_pages(gaps: list[dict], audit_date) -> None:
    """
    For HIGH priority keyword gaps with action = New page,
    write a task into the Content Calendar DB for the content agent.
    Only handoff keywords with volume > 300 and difficulty < 60.
    Cap at 3 per audit run to avoid flooding the content agent.
    """
    candidates = [
        g for g in gaps
        if g.get("search_volume", 0) > 300
        and g.get("difficulty", 100) < 60
    ]
    for gap in candidates[:3]:
        keyword = gap["keyword"]
        brief = (
            f"Keyword: {keyword}. "
            f"Search volume: {gap.get('search_volume')}. "
            f"Intent: {gap.get('intent', 'informational')}. "
            f"Competitor ranking for this: {gap.get('competitor')} at position {gap.get('competitor_pos')}. "
            f"Write a blog article targeting this keyword. Beat the competitor's page."
        )
        notion_tasks.handoff_to_content_agent(
            keyword=keyword,
            brief=brief,
            platform="blog",
            audit_date=audit_date,
        )
        logger.info("Handed off to content agent: %s", keyword)
