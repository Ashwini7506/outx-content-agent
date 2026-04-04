import { Github, ArrowUpRight, FileText, Linkedin, MessageSquare, Mail, Twitter } from "lucide-react";

// ── Replace these with your real URLs ────────────────────────────────────────
const GITHUB_URL = "https://github.com/outx-ai/content-agent";
const VIDEO_URL  = "https://www.loom.com/embed/YOUR_LOOM_ID"; // paste your Loom embed URL here
// ─────────────────────────────────────────────────────────────────────────────

export default function Page() {
  return (
    <div className="min-h-screen flex flex-col">

      {/* Nav */}
      <nav className="flex items-center justify-between px-6 md:px-10 py-4 border-b border-zinc-100">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold">ContentAgent</span>
          <span className="text-[11px] bg-zinc-100 text-zinc-500 px-2 py-0.5 rounded-md font-medium">by OutX.AI</span>
        </div>
        <a
          href={GITHUB_URL}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-1.5 text-sm font-medium text-zinc-600 hover:text-zinc-900 transition-colors"
        >
          <Github className="w-4 h-4" />
          GitHub
        </a>
      </nav>

      <main className="flex-1 w-full max-w-3xl mx-auto px-6 md:px-0">

        {/* Hero */}
        <section className="pt-20 pb-14">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-4">OutX.AI · Autonomous Marketing</p>
          <h1 className="text-4xl md:text-5xl font-bold tracking-tight leading-tight mb-5">
            Content that writes<br />itself. Every day.
          </h1>
          <p className="text-base text-zinc-500 leading-relaxed max-w-lg mb-8">
            A Python agent that runs on a daily schedule — writing LinkedIn posts, blog articles, Reddit comments, newsletters, and more. Outputs drafts to Notion. No human needed until review.
          </p>
          <div className="flex items-center gap-3">
            <a
              href={GITHUB_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg bg-zinc-900 hover:bg-zinc-700 text-white text-sm font-medium transition-colors"
            >
              <Github className="w-4 h-4" />
              Clone the repo
            </a>
            <a
              href={`${GITHUB_URL}#readme`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-lg border border-zinc-200 hover:border-zinc-300 text-sm font-medium text-zinc-700 transition-colors"
            >
              README <ArrowUpRight className="w-3.5 h-3.5" />
            </a>
          </div>
        </section>

        {/* Video */}
        <section className="pb-16">
          <div className="aspect-video w-full rounded-xl overflow-hidden border border-zinc-100 bg-zinc-50">
            <iframe
              src={VIDEO_URL}
              className="w-full h-full"
              allowFullScreen
            />
          </div>
          <p className="text-xs text-zinc-400 mt-3 text-center">
            Watch a full walkthrough of how the agent works
          </p>
        </section>

        {/* Divider */}
        <div className="border-t border-zinc-100" />

        {/* What it creates */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-8">What it creates</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[
              { icon: <Linkedin className="w-4 h-4 text-blue-500" />,        title: "LinkedIn Posts",        desc: "CTA posts on odd weeks, thought leadership on even weeks. Hook-first, algorithm-aware, brand-voice enforced." },
              { icon: <FileText className="w-4 h-4 text-emerald-500" />,     title: "Blog Articles",         desc: "1,200–2,500 word SEO-optimised articles. Triggered by the weekly calendar or directly by the SEO agent." },
              { icon: <MessageSquare className="w-4 h-4 text-orange-500" />, title: "Reddit Comments × 10",  desc: "Finds 10 live threads matching OutX keywords. Selects a brand personality per thread. Value-first comments." },
              { icon: <Mail className="w-4 h-4 text-violet-500" />,          title: "Newsletter",            desc: "Alternates weekly: The Signal (curated insights) and The Playbook (one tactical deep-dive)." },
              { icon: <Twitter className="w-4 h-4 text-sky-500" />,          title: "Twitter / X",           desc: "One sharp idea, 280 chars. Direct, slightly contrarian. Runs Wednesday and Friday." },
              { icon: <Linkedin className="w-4 h-4 text-blue-400" />,        title: "LinkedIn Pulse",        desc: "600–1,000 word founder-voice articles. One lesson, one experience, one framework. Runs every Thursday." },
            ].map((f) => (
              <div key={f.title} className="flex gap-4 p-5 rounded-xl border border-zinc-100 hover:border-zinc-200 transition-colors">
                <div className="mt-0.5 shrink-0">{f.icon}</div>
                <div>
                  <p className="text-sm font-semibold text-zinc-900 mb-1">{f.title}</p>
                  <p className="text-xs text-zinc-500 leading-relaxed">{f.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Divider */}
        <div className="border-t border-zinc-100" />

        {/* Weekly schedule */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">Schedule</p>
          <h2 className="text-xl font-bold mb-8">What runs, and when</h2>
          <div className="border border-zinc-100 rounded-xl overflow-hidden divide-y divide-zinc-100">
            {[
              { day: "Monday",    content: "Newsletter + 10 Reddit comments",                         dim: false },
              { day: "Tuesday",   content: "LinkedIn post + Blog article",                            dim: false },
              { day: "Wednesday", content: "Twitter post + Reddit post",                              dim: false },
              { day: "Thursday",  content: "LinkedIn Pulse article + 10 Reddit comments",             dim: false },
              { day: "Friday",    content: "Blog article + Twitter post",                             dim: false },
              { day: "Saturday",  content: "Weekly analysis report",                                  dim: true  },
              { day: "Sunday",    content: "Rest",                                                    dim: true  },
            ].map((row) => (
              <div key={row.day} className="flex items-center gap-6 px-5 py-3.5 hover:bg-zinc-50 transition-colors">
                <span className="text-sm text-zinc-400 w-24 shrink-0">{row.day}</span>
                <span className={`text-sm ${row.dim ? "text-zinc-400" : "text-zinc-900"}`}>{row.content}</span>
              </div>
            ))}
          </div>
        </section>

        {/* Divider */}
        <div className="border-t border-zinc-100" />

        {/* How it works */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">Architecture</p>
          <h2 className="text-xl font-bold mb-8">How it works</h2>
          <ol className="space-y-6">
            {[
              { title: "Check for SEO handoffs",  desc: "Queries the shared Notion Content Calendar for tasks written by the SEO agent — keyword and brief already filled, ready to execute." },
              { title: "Plan today's calendar",   desc: "Calls the generate_content_calendar skill with today's date and ISO week number. Claude returns a JSON list of tasks for the day." },
              { title: "Run the right skill",     desc: "Each task routes to a dedicated writing skill: write_linkedin_post, write_blog_article, write_reddit_comment, write_newsletter, write_twitter_post, or write_linkedin_pulse." },
              { title: "Apply brand voice",       desc: "Every skill loads the brand brief — OutX personas (Hunter / Builder), five content pillars, tone rules, and platform-specific constraints." },
              { title: "Save to Notion + Slack",  desc: "Output written as blocks into a Notion calendar page. Status = Draft. Slack notification fires with the direct link for human review." },
            ].map((s, i) => (
              <li key={s.title} className="flex gap-5">
                <span className="text-sm font-mono text-zinc-300 w-5 shrink-0 pt-0.5">{i + 1}</span>
                <div>
                  <p className="text-sm font-semibold text-zinc-900 mb-1">{s.title}</p>
                  <p className="text-sm text-zinc-500 leading-relaxed">{s.desc}</p>
                </div>
              </li>
            ))}
          </ol>
        </section>

        {/* Divider */}
        <div className="border-t border-zinc-100" />

        {/* Stack */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-8">Stack</p>
          <div className="grid grid-cols-4 gap-6 text-center">
            {[
              { label: "Language", value: "Python 3"    },
              { label: "LLM",      value: "Claude Haiku"},
              { label: "API",      value: "OpenRouter"  },
              { label: "Output",   value: "Notion"      },
              { label: "Deploy",   value: "Railway"     },
              { label: "Cron",     value: "Daily 12pm"  },
              { label: "Alerts",   value: "Slack"       },
              { label: "Channels", value: "6 platforms" },
            ].map((t) => (
              <div key={t.label}>
                <p className="text-[10px] uppercase tracking-widest text-zinc-400 mb-1">{t.label}</p>
                <p className="text-sm font-semibold text-zinc-700">{t.value}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Clone CTA */}
        <section className="pb-24">
          <div className="border border-zinc-100 rounded-2xl px-8 py-12 text-center">
            <h3 className="text-lg font-bold mb-2">Run it yourself</h3>
            <p className="text-sm text-zinc-500 mb-5 max-w-sm mx-auto">Clone the repo, add your API keys, deploy to Railway. The agent runs itself from there.</p>
            <code className="block bg-zinc-50 border border-zinc-200 rounded-lg px-4 py-2.5 text-sm text-zinc-600 font-mono mb-5 inline-block">
              git clone {GITHUB_URL}
            </code>
            <br />
            <a
              href={GITHUB_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-zinc-900 hover:bg-zinc-700 text-white text-sm font-medium transition-colors"
            >
              <Github className="w-4 h-4" /> View on GitHub
            </a>
          </div>
        </section>
      </main>

      <footer className="border-t border-zinc-100 px-6 md:px-10 py-5 flex items-center justify-between">
        <span className="text-xs text-zinc-400">ContentAgent · OutX.AI</span>
        <a href={GITHUB_URL} target="_blank" rel="noopener noreferrer" className="text-xs text-zinc-400 hover:text-zinc-600 transition-colors flex items-center gap-1">
          <Github className="w-3 h-3" /> github.com/outx-ai/content-agent
        </a>
      </footer>
    </div>
  );
}
