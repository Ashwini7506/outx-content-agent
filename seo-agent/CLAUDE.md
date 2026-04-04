# SEO Agent — OutX

This is the OutX SEO agent. It uses DataForSEO REST API to pull live data, runs LLM analysis via OpenRouter, and saves findings to Notion.

## How to Run

```bash
cd seo-agent
pip install -r requirements.txt
cp .env.example .env  # fill in real credentials

python main.py                     # full weekly audit
python main.py --gap               # keyword gap only
python main.py --aeo               # AEO / LLM visibility audit only
python main.py --strategy          # SEO strategy report
python main.py --page <url>        # deep audit a single page
python main.py --competitor <name> # generate OutX vs <competitor> page
```

## What It Does

| Command | DataForSEO calls | LLM skill | Notion output |
|---|---|---|---|
| Full audit | ranked_keywords, onpage, domain_intersection, llm_mentions | meta_rewrite, keyword_gap, page_analysis, aeo_audit | 4 pages |
| --gap | ranked_keywords, domain_intersection, bulk_difficulty, search_intent | keyword_gap | 1 page |
| --aeo | llm_mentions ×5 | aeo_audit | 1 page |
| --strategy | ranked_keywords, competitors_domain, domain_intersection | seo_strategy | 1 page |
| --page <url> | on_page/instant_pages | page_analysis | 1 page |
| --competitor <name> | none | competitor_pages | 1 page |

## Skills Available
- `meta_rewrite` — rewrite underperforming meta titles + descriptions
- `keyword_gap` — prioritize competitor keyword gaps
- `page_analysis` — deep single-page SEO + GEO audit
- `aeo_audit` — AI/LLM visibility report + action plan
- `competitor_pages` — generate OutX vs [competitor] comparison page
- `sitemap_audit` — validate sitemap structure
- `seo_strategy` — full strategic SEO roadmap

## Output
All findings → Notion SEO Tasks DB (NOTION_SEO_TASKS_DB)
All pages created with Status = "Needs Review"
Human reviews findings → implements fixes or hands off to content agent
