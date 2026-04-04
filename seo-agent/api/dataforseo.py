"""
DataForSEO REST API wrapper.

All calls use HTTP Basic Auth (login:password).
Base URL: https://api.dataforseo.com/v3/

Each method returns the parsed `result` list from the API response,
or raises RuntimeError on failure.
"""

import logging
from typing import Any

import requests

from config.settings import DATAFORSEO_LOGIN, DATAFORSEO_PASSWORD
from config.targets import LOCATION_CODE, LANGUAGE_CODE

logger = logging.getLogger(__name__)

_BASE_URL = "https://api.dataforseo.com/v3"
_AUTH     = (DATAFORSEO_LOGIN, DATAFORSEO_PASSWORD)


def _post(endpoint: str, payload: list[dict]) -> list[dict]:
    """POST to DataForSEO, return the result items or raise on error."""
    url = f"{_BASE_URL}/{endpoint}"
    logger.info("DataForSEO POST %s", endpoint)
    response = requests.post(url, auth=_AUTH, json=payload)
    response.raise_for_status()
    data = response.json()

    if data.get("status_code") != 20000:
        raise RuntimeError(f"DataForSEO error {data.get('status_code')}: {data.get('status_message')}")

    results = []
    for task in data.get("tasks", []):
        if task.get("status_code") != 20000:
            logger.warning("Task error %s: %s", task.get("status_code"), task.get("status_message"))
            continue
        for item in task.get("result", []) or []:
            results.append(item)

    return results


# ── Ranked keywords ────────────────────────────────────────────────────────────

def get_ranked_keywords(domain: str, limit: int = 200) -> list[dict]:
    """
    Return keywords the domain currently ranks for, with position and volume.
    Endpoint: dataforseo_labs/google/ranked_keywords/live
    """
    payload = [{
        "target":          domain,
        "location_code":   LOCATION_CODE,
        "language_code":   LANGUAGE_CODE,
        "limit":           limit,
        "order_by":        ["keyword_data.keyword_info.search_volume,desc"],
    }]
    results = _post("dataforseo_labs/google/ranked_keywords/live", payload)
    keywords = []
    for r in results:
        for item in r.get("items") or []:
            kd = item.get("keyword_data", {})
            ri = item.get("ranked_serp_element", {}).get("serp_item", {})
            keywords.append({
                "keyword":       kd.get("keyword"),
                "position":      ri.get("rank_absolute"),
                "url":           ri.get("url"),
                "search_volume": kd.get("keyword_info", {}).get("search_volume", 0),
                "cpc":           kd.get("keyword_info", {}).get("cpc", 0),
            })
    return keywords


# ── Competitor analysis ────────────────────────────────────────────────────────

def get_competitors(domain: str, limit: int = 10) -> list[dict]:
    """
    Return domains competing for the same keywords.
    Endpoint: dataforseo_labs/google/competitors_domain/live
    """
    payload = [{
        "target":        domain,
        "location_code": LOCATION_CODE,
        "language_code": LANGUAGE_CODE,
        "limit":         limit,
    }]
    results = _post("dataforseo_labs/google/competitors_domain/live", payload)
    competitors = []
    for r in results:
        for item in r.get("items") or []:
            competitors.append({
                "domain":           item.get("domain"),
                "avg_position":     item.get("avg_position"),
                "intersections":    item.get("intersections"),  # shared keywords
                "competitor_metrics": item.get("metrics", {}),
            })
    return competitors


# ── Keyword gap (domain intersection) ─────────────────────────────────────────

def get_keyword_gap(target: str, competitors: list[str], limit: int = 100) -> list[dict]:
    """
    Find keywords competitors rank for that the target does not rank in top 20.
    Endpoint: dataforseo_labs/google/domain_intersection/live
    Runs one call per competitor and merges results.
    """
    gaps = []
    for competitor in competitors:
        payload = [{
            "target1":       target,
            "target2":       competitor,
            "location_code": LOCATION_CODE,
            "language_code": LANGUAGE_CODE,
            "limit":         limit,
            "filters":       [
                ["target1_intersection", "=", False],  # target doesn't rank
                "and",
                ["keyword_data.keyword_info.search_volume", ">", 100],
            ],
        }]
        try:
            results = _post("dataforseo_labs/google/domain_intersection/live", payload)
            for r in results:
                for item in r.get("items") or []:
                    kd   = item.get("keyword_data", {})
                    ki   = kd.get("keyword_info", {})
                    gaps.append({
                        "keyword":        kd.get("keyword"),
                        "search_volume":  ki.get("search_volume", 0),
                        "cpc":            ki.get("cpc", 0),
                        "competitor":     competitor,
                        "competitor_pos": item.get("target2_position"),
                    })
        except Exception as exc:
            logger.warning("Keyword gap call failed for %s: %s", competitor, exc)

    # Deduplicate by keyword, keep highest-volume entry
    seen: dict[str, dict] = {}
    for gap in gaps:
        kw = gap["keyword"]
        if kw not in seen or gap["search_volume"] > seen[kw]["search_volume"]:
            seen[kw] = gap
    return sorted(seen.values(), key=lambda x: x["search_volume"], reverse=True)


# ── Keyword difficulty + intent ────────────────────────────────────────────────

def get_keyword_difficulty(keywords: list[str]) -> dict[str, int]:
    """
    Return difficulty score (0–100) for each keyword.
    Endpoint: dataforseo_labs/google/bulk_keyword_difficulty/live
    """
    payload = [{
        "keywords":      keywords,
        "location_code": LOCATION_CODE,
        "language_code": LANGUAGE_CODE,
    }]
    results = _post("dataforseo_labs/google/bulk_keyword_difficulty/live", payload)
    difficulty = {}
    for r in results:
        for item in r.get("items") or []:
            difficulty[item["keyword"]] = item.get("keyword_difficulty", 0)
    return difficulty


def get_keyword_intent(keywords: list[str]) -> dict[str, str]:
    """
    Return intent classification for each keyword.
    Endpoint: dataforseo_labs/google/search_intent/live
    """
    payload = [{
        "keywords":      keywords,
        "location_code": LOCATION_CODE,
        "language_code": LANGUAGE_CODE,
    }]
    results = _post("dataforseo_labs/google/search_intent/live", payload)
    intent_map = {}
    for r in results:
        for item in r.get("items") or []:
            intent_map[item["keyword"]] = item.get("search_intent", "unknown")
    return intent_map


# ── On-page analysis ───────────────────────────────────────────────────────────

def get_page_content(url: str) -> dict[str, Any]:
    """
    Fetch the actual text content of a page for deep analysis.
    Endpoint: on_page/content_parsing
    Returns plain text, word count, headings structure.
    """
    payload = [{"url": url}]
    results = _post("on_page/content_parsing", payload)
    if not results:
        return {}
    item = results[0].get("items", [{}])[0] if results[0].get("items") else {}
    return {
        "url":        url,
        "plain_text": item.get("plain_text", ""),
        "word_count": item.get("plain_text_word_count", 0),
        "headings":   item.get("headings", []),
    }


def get_serp_competitors(keyword: str, limit: int = 5) -> list[dict]:
    """
    Fetch top SERP results for a keyword — used to see what's outranking OutX.
    Endpoint: serp/google/organic/live/advanced
    """
    payload = [{
        "keyword":       keyword,
        "location_code": LOCATION_CODE,
        "language_code": LANGUAGE_CODE,
        "device":        "desktop",
        "depth":         limit,
    }]
    results = _post("serp/google/organic/live/advanced", payload)
    items = []
    for r in results:
        for item in r.get("items") or []:
            if item.get("type") == "organic":
                items.append({
                    "position":    item.get("rank_absolute"),
                    "url":         item.get("url"),
                    "title":       item.get("title"),
                    "description": item.get("description"),
                    "domain":      item.get("domain"),
                })
    return items


def get_onpage_data(url: str) -> dict[str, Any]:
    """
    Fetch meta title, description, and basic on-page data for a URL.
    Endpoint: on_page/instant_pages
    """
    payload = [{
        "url":                   url,
        "load_resources":        False,
        "enable_javascript":     False,
        "custom_js":             None,
    }]
    results = _post("on_page/instant_pages", payload)
    if not results:
        return {}
    page = results[0].get("items", [{}])[0] if results[0].get("items") else {}
    meta = page.get("meta", {})
    return {
        "url":              url,
        "title":            meta.get("title"),
        "description":      meta.get("description"),
        "h1":               meta.get("htags", {}).get("h1", []),
        "word_count":       page.get("content", {}).get("plain_text_word_count"),
        "status_code":      page.get("status_code"),
    }


# ── LLM mention tracking (AEO) ────────────────────────────────────────────────

def get_llm_mentions(keyword: str) -> dict[str, Any]:
    """
    Check how often outx.ai is mentioned in LLM responses for a keyword.
    Endpoint: ai_optimization/llm_mentions/search/live
    """
    payload = [{
        "keyword":       keyword,
        "location_code": LOCATION_CODE,
        "language_code": LANGUAGE_CODE,
    }]
    try:
        results = _post("ai_optimization/llm_mentions/search/live", payload)
        mentions = []
        for r in results:
            for item in r.get("items") or []:
                mentions.append({
                    "domain":    item.get("domain"),
                    "url":       item.get("url"),
                    "llm":       item.get("llm_name"),
                    "mentions":  item.get("mention_count", 0),
                })
        return {"keyword": keyword, "mentions": mentions}
    except Exception as exc:
        logger.warning("LLM mentions call failed for '%s': %s", keyword, exc)
        return {"keyword": keyword, "mentions": []}
