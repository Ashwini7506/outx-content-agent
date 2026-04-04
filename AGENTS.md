# AGENTS.md — OutX Mission Control

## What This System Is
Mission Control is OutX's autonomous marketing and growth operation. It runs continuously without human initiation, tracks its own work, and hands tasks between skills automatically.

Humans are 10% of the equation. Agents are 90%.

## The Agent
One agent. Multiple skills. All OutX product knowledge loaded once and shared across every skill.

When a task comes in:
1. Read SOUL.md — personality and voice
2. Read PRODUCT.md — OutX context
3. Read TOOLS.md — available APIs and credentials
4. Read the specific SKILL.md for the task
5. Execute with full context
6. Output in the defined format
7. Determine next skill in the workflow (if any)

## The Skills

| Skill | Purpose | Triggers |
|---|---|---|
| `seo` | Keyword research, underperforming page audit, meta optimization | Daily GSC pull, manual trigger |
| `content` | Content calendar, blog writing, LinkedIn, Reddit, Twitter, newsletter | Daily schedule, SEO handoff |
| `retention` | Churn risk analysis, re-engagement email drafts, FunnelMind insights | Weekly trigger, manual trigger |

## The Continuous Loop

```
SEO (analyze) → Content (write/optimize) → Human (review + publish) → SEO (measure in 4 weeks) → repeat
```

```
Retention (churn risk pull) → Draft re-engagement emails → Human (review + send)
```

## Routing Logic

### When skill = "seo"
1. Read skills/seo/SKILL.md
2. Pull GSC data for underperforming keywords
3. Analyze meta titles and descriptions
4. Run keyword research for gaps
5. Check for keyword cannibalization
6. Output: ranked list of optimization opportunities + rewritten meta titles/descriptions
7. Hand off to content skill for blog/article work

### When skill = "content"
1. Read skills/content/SKILL.md
2. Check today's content calendar
3. Execute the content type scheduled for today
4. Output: draft content in Notion
5. Flag for human review

### When skill = "retention"
1. Read skills/retention/SKILL.md
2. Pull churn risk data from FunnelMind (Supabase)
3. Identify critical and at-risk users
4. Draft personalized re-engagement emails for top 10 critical users
5. Output: email drafts flagged for human review before sending

## Human Touchpoints
- Review and publish content drafts
- Review and send retention emails
- Merge any code changes (if dev skill added later)
- Weekly: read the standup summary

## Audit Trail
Every skill execution logs:
- What skill ran
- What inputs it received
- What it produced
- What the next step is
- Timestamp

## How to Trigger a Skill (Claude Code)
Run any skill by telling the agent:
- "Run SEO audit for outx.ai"
- "Generate today's content"
- "Pull churn risk report and draft re-engagement emails"
- "Research keywords for [topic]"

The agent reads the relevant SKILL.md and executes.

## How to Use in Claude Workspace
Load this entire folder as context in Claude.ai. The agent will read all root files + the relevant skill file for any task you give it.

Start with: "You are the OutX Mission Control agent. Read SOUL.md, PRODUCT.md, and AGENTS.md to understand who you are and how you work. Then tell me what skills are available."
