import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM (OpenRouter) ──────────────────────────────────────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
LLM_MODEL          = os.getenv("LLM_MODEL", "anthropic/claude-haiku-4-5")

# ── DataForSEO ────────────────────────────────────────────────────────────────
DATAFORSEO_LOGIN    = os.getenv("DATAFORSEO_LOGIN")
DATAFORSEO_PASSWORD = os.getenv("DATAFORSEO_PASSWORD")

# ── Notion ────────────────────────────────────────────────────────────────────
NOTION_API_KEY      = os.getenv("NOTION_API_KEY")
NOTION_SEO_TASKS_DB        = os.getenv("NOTION_SEO_TASKS_DB")         # SEO audit findings DB (optional separate DB)
NOTION_CONTENT_CALENDAR_DB = os.getenv("NOTION_CONTENT_CALENDAR_DB")  # Shared with content agent
