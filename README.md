# OutX Autonomous Marketing

Two AI agents that run OutX's entire marketing operation — no humans in the loop.

**Live demo:** [outx-content-agent.vercel.app](https://outx-content-agent.vercel.app)

---

## What's in this repo

```
outx-content-agent/
├── seo-agent/        ← Weekly SEO audit agent (Python + DataForSEO + Claude)
├── content-agent/    ← Daily content writing agent (Python + OpenRouter + Claude)
└── web/              ← Landing page (Next.js → Vercel)
```

---

## How they work together

**Every Sunday** — the SEO agent runs a 5-phase audit:
1. Pulls all keywords outx.ai ranks for in positions 4–15
2. Rewrites underperforming meta titles and descriptions
3. Finds keyword gaps vs Brandwatch, PhantomBuster, Expandi
4. Deep-audits the 3 weakest pages and writes improvement briefs
5. Checks OutX's visibility in ChatGPT and Perplexity (AEO audit)

High-priority gaps and improvement briefs are written into a shared **Notion Content Calendar** with `Source = SEO Agent`.

**Every day at 12pm** — the content agent wakes up, checks for SEO handoffs, then runs its normal calendar:

| Day | Content |
|-----|---------|
| Monday | Newsletter + 10 Reddit comments |
| Tuesday | LinkedIn post + Blog article |
| Wednesday | Twitter post + Reddit post |
| Thursday | LinkedIn Pulse article + 10 Reddit comments |
| Friday | Blog article + Twitter post |

All output is saved to Notion as drafts. Slack notification fires with a direct link for human review before publishing.

---

## SEO Agent

```bash
cd seo-agent
python main.py                        # full weekly audit
python main.py --gap                  # keyword gap only
python main.py --aeo                  # AEO audit only
python main.py --strategy             # 2-week SEO roadmap
python main.py --page <url>           # deep audit a single page
python main.py --competitor <name>    # OutX vs <competitor> brief
```

**Stack:** Python 3 · Claude Haiku · DataForSEO · Notion · Railway · weekly cron

**Setup:**
```bash
cp seo-agent/.env.example seo-agent/.env
# fill in DATAFORSEO_LOGIN, DATAFORSEO_PASSWORD, NOTION_TOKEN, ANTHROPIC_API_KEY
```

---

## Content Agent

```bash
cd content-agent
python main.py    # runs today's content
```

**Stack:** Python 3 · Claude Haiku · OpenRouter · Notion · Railway · daily cron at 12pm

**Setup:**
```bash
cp content-agent/.env.example content-agent/.env
# fill in OPENROUTER_API_KEY, NOTION_TOKEN, SLACK_WEBHOOK_URL
```

---

## Deploy

Both agents deploy to **Railway** — one service per agent, each with its own cron schedule.

The landing page deploys to **Vercel** — connect the repo, set root directory to `web/`.

---

## Quick start

```bash
git clone https://github.com/Ashwini7506/outx-content-agent
cd outx-content-agent

# SEO agent
cd seo-agent && pip install -r requirements.txt
cp .env.example .env   # add your keys
python main.py

# Content agent
cd ../content-agent && pip install -r requirements.txt
cp .env.example .env   # add your keys
python main.py
```
