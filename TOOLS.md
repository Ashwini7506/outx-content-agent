# TOOLS.md — API Keys and Endpoints

## Google Search Console
- Service Account: [GSC_SERVICE_ACCOUNT_EMAIL]
- Key File: [PATH_TO_GSC_KEY_JSON]
- Property: https://outx.ai/
- Use for: pulling keyword rankings, impressions, CTR, position data

## Google Analytics
- Property ID: [GA_PROPERTY_ID]
- Service Account: [SAME_AS_GSC]
- Use for: traffic sources, bounce rate, session duration, conversion events

## Mixpanel
- Project ID: [MIXPANEL_PROJECT_ID]
- Service Account Username: [MIXPANEL_SERVICE_ACCOUNT_USERNAME]
- Service Account Secret: [MIXPANEL_SERVICE_ACCOUNT_SECRET]
- Use for: user behavior, funnel analysis, retention metrics

## Supabase (FunnelMind)
- URL: [SUPABASE_URL]
- Anon Key: [SUPABASE_ANON_KEY]
- Service Role Key: [SUPABASE_SERVICE_ROLE_KEY]
- Use for: reading user_snapshots, metrics_daily, churn scores

## FunnelMind Dashboard
- URL: retention-agent.vercel.app
- Password: [FUNNELMIND_PASSWORD]
- Use for: viewing churn risk scores, funnel health, AI user stories

## OpenRouter (Claude API)
- API Key: [OPENROUTER_API_KEY]
- Model: anthropic/claude-haiku-4-5
- Use for: content generation, SEO rewrites, retention email drafts

## Notion
- API Token: [NOTION_API_TOKEN]
- Content Calendar DB: [NOTION_CONTENT_CALENDAR_DB_ID]
- SEO Tasks DB: [NOTION_SEO_TASKS_DB_ID]
- Use for: task creation, content drafts, audit trail

## Reddit (Crowd Reply / n8n)
- n8n Webhook: [N8N_WEBHOOK_URL]
- Crowd Reply Account: [CROWD_REPLY_CREDENTIALS]
- Use for: finding Reddit threads, posting comments, upvoting

## GitHub
- PAT: [GITHUB_PAT]
- Org: outx-ai
- Rule: NEVER commit directly to main. Always create a branch.

## DataForSEO API
- Login: [DATAFORSEO_LOGIN]
- Password: [DATAFORSEO_PASSWORD]
- Use for: keyword research, SERP analysis, AEO intent queries, competitor analysis

## SERP API
- Key: [SERP_API_KEY]
- Use for: real-time Google search results for keyword research

## Resend (Email)
- API Key: [RESEND_API_KEY]
- Use for: sending retention re-engagement emails via FunnelMind
