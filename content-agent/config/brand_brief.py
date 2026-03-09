BRAND_BRIEF = """
BRAND: OutX.ai
DESCRIPTION: Browser-based LinkedIn intelligence and automation platform. Chrome extension. No LinkedIn passwords or cookies. Browser-native execution.

PERSONAS:
1. The Hunter (Sales) — SDRs, AEs, RevOps, B2B Founders, Sales Directors
   Pain: Cold outreach is dying. Needs warm LinkedIn intent signals.
   Tone: Direct, authoritative, data-confident. Specific outcomes. Numbers.

2. The Builder (Creator) — Solo founders, consultants, coaches, freelancers, thought leaders
   Pain: LinkedIn rewards consistency but they're too busy.
   Tone: Energetic, motivating, insider-knowledge. Punchy. Urgency without hype.

CONTENT PILLARS:
1. LinkedIn Intent Signals & Social Listening
2. LinkedIn Personal Branding & Growth Automation
3. LinkedIn Data Extraction & Lead Enrichment
4. LinkedIn Automation Safety & Compliance
5. LinkedIn Strategy for B2B Growth

TONE RULES:
- Use "you" heavily. Make the reader feel directly addressed.
- No em dashes. Use periods or commas.
- Short sentences hit harder. Mix 3-word sentences with 20-word ones.
- Safety is always acknowledged proactively. Browser-native. No passwords. No cookies.
- Never say: leverage, synergy, "in today's digital landscape", "game-changing", "revolutionary"
- Always include: specific outcomes, specific features, specific user actions

SAFETY POSITIONING (always reinforce):
- Browser-native execution. No LinkedIn credentials shared with OutX servers.
- Human-behavior simulation. LinkedIn limit-compliant.
- No cookies, no passwords, no server-side bots.

COMPETITIVE ADVANTAGE:
- vs Taplio: OutX adds social listening + lead export
- vs PhantomBuster: Browser-native (safer), unified UX
- vs Apollo: Enriches from LinkedIn natively, real-time intent signals
- vs Sales Navigator: Exports and automates what Sales Nav only shows manually

MESSAGING:
- Sales audience: "Track every LinkedIn mention that matters."
- Creator audience: "Stay visible, even when you're offline."
- Agency audience: "Your clients' LinkedIn intelligence, unified."
"""

PLATFORMS = {
    "linkedin": {
        "account": "brand",
        "days": ["tuesday", "thursday"],
        "formats": {
            "tuesday": "short_post",
            "thursday": "pulse_article"
        }
    },
    "twitter_wednesday": {
        "account": "week_dependent",  # odd weeks = founder, even weeks = brand
        "days": ["wednesday"],
        "formats": {
            "wednesday": "post"
        }
    },
    "twitter_brand": {
        "account": "brand",
        "days": ["friday"],
        "formats": {
            "friday": "post"
        }
    },
    "reddit_brand": {
        "account": "brand",
        "days": ["monday", "thursday"],
        "formats": {
            "monday": "comments",   # 10 comments on 10 threads
            "thursday": "comments"  # 10 comments on 10 threads
        }
    },
    "reddit_wednesday": {
        "account": "week_dependent",  # odd weeks = founder, even weeks = brand
        "days": ["wednesday"],
        "formats": {
            "wednesday": "post"
        }
    },
    "substack": {
        "account": "brand",
        "days": ["monday"],
        "formats": {
            "monday": "newsletter"
        }
    },
    "notion_blog": {
        "account": "human",  # human publishes manually
        "days": ["tuesday", "friday"],
        "formats": {
            "tuesday": "blog_article",
            "friday": "blog_article"
        }
    }
}

WEEKLY_SCHEDULE = {
    "monday": ["newsletter", "reddit_comments"],
    "tuesday": ["linkedin_post", "blog"],
    "wednesday": ["twitter_post", "reddit_post"],  # account determined by week parity
    "thursday": ["linkedin_pulse", "reddit_comments"],
    "friday": ["blog", "twitter_brand_post"]
}

WEDNESDAY_CADENCE = {
    "odd_weeks": "founder",   # founder account posts on Twitter + Reddit
    "even_weeks": "brand"     # brand account posts on Twitter + Reddit
}

NEWSLETTER_CADENCE = {
    "odd_weeks": "OutX product updates — new features, improvements, changelog",
    "even_weeks": "OutX use cases — real stories, practical applications, results"
}
