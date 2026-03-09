import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM API (OpenRouter) ──────────────────────────────────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "anthropic/claude-haiku-4.5")

# ── Notion ────────────────────────────────────────────────────────────────────
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_CONTENT_CALENDAR_DB = os.getenv("NOTION_CONTENT_CALENDAR_DB")  # database ID
NOTION_WEEKLY_REPORTS_DB   = os.getenv("NOTION_WEEKLY_REPORTS_DB")    # database ID

# ── Platform Credentials ──────────────────────────────────────────────────────
LINKEDIN_EMAIL    = os.getenv("LINKEDIN_EMAIL")
LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD")

TWITTER_FOUNDER_EMAIL    = os.getenv("TWITTER_FOUNDER_EMAIL")
TWITTER_FOUNDER_PASSWORD = os.getenv("TWITTER_FOUNDER_PASSWORD")

TWITTER_BRAND_EMAIL    = os.getenv("TWITTER_BRAND_EMAIL")
TWITTER_BRAND_PASSWORD = os.getenv("TWITTER_BRAND_PASSWORD")

REDDIT_BRAND_USERNAME = os.getenv("REDDIT_BRAND_USERNAME")
REDDIT_BRAND_PASSWORD = os.getenv("REDDIT_BRAND_PASSWORD")

REDDIT_FOUNDER_USERNAME = os.getenv("REDDIT_FOUNDER_USERNAME")
REDDIT_FOUNDER_PASSWORD = os.getenv("REDDIT_FOUNDER_PASSWORD")

SUBSTACK_EMAIL    = os.getenv("SUBSTACK_EMAIL")
SUBSTACK_PASSWORD = os.getenv("SUBSTACK_PASSWORD")

# ── OutX Reddit Discovery API ─────────────────────────────────────────────────
OUTX_API_KEY      = os.getenv("OUTX_API_KEY")
OUTX_API_BASE_URL = os.getenv("OUTX_API_BASE_URL", "https://app.outx.ai/api")

# ── Cron ──────────────────────────────────────────────────────────────────────
CRON_HOUR   = 12  # 12pm daily
CRON_MINUTE = 0
