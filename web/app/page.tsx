import {
  Github,
  ArrowUpRight,
  Search,
  FileEdit,
  BarChart2,
  Brain,
  Link2,
  AlertTriangle,
  FileText,
  Linkedin,
  MessageSquare,
  Mail,
  Twitter,
  ArrowRight,
} from "lucide-react";

// ── Replace these with your real URLs ────────────────────────────────────────
const GITHUB_URL = "https://github.com/Ashwini7506/outx-content-agent";
const VIDEO_URL  = "https://www.loom.com/embed/YOUR_LOOM_ID"; // paste your Loom embed URL here
// ─────────────────────────────────────────────────────────────────────────────

export default function Page() {
  return (
    <div className="min-h-screen flex flex-col">

      {/* Nav */}
      <nav className="flex items-center justify-between px-6 md:px-10 py-4 border-b border-zinc-100">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold">OutX Agents</span>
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
            Two agents.<br />Zero manual work.
          </h1>
          <p className="text-base text-zinc-500 leading-relaxed max-w-lg mb-8">
            A weekly SEO agent audits rankings, finds keyword gaps, rewrites underperforming metas, and hands improvement briefs to a daily content agent — which writes and publishes across six channels automatically.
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
            Watch how both agents work together end-to-end
          </p>
        </section>

        {/* Divider */}
        <div className="border-t border-zinc-100" />

        {/* How they connect */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">The loop</p>
          <h2 className="text-xl font-bold mb-8">How they work together</h2>
          <div className="flex flex-col sm:flex-row items-stretch gap-3">
            {/* SEO Agent box */}
            <div className="flex-1 border border-zinc-100 rounded-xl p-5">
              <div className="flex items-center gap-2 mb-3">
                <div className="w-6 h-6 rounded-md bg-violet-50 flex items-center justify-center">
                  <Search className="w-3.5 h-3.5 text-violet-500" />
                </div>
                <span className="text-sm font-semibold">SEO Agent</span>
                <span className="text-[10px] bg-zinc-100 text-zinc-400 px-1.5 py-0.5 rounded font-medium ml-auto">Sunday</span>
              </div>
              <ul className="space-y-1.5">
                {["Pulls ranked keywords (position 4–15)", "Rewrites underperforming meta titles", "Finds keyword gaps vs competitors", "Scores and briefs weak pages", "Checks LLM / AEO visibility"].map((item) => (
                  <li key={item} className="flex items-start gap-2 text-xs text-zinc-500">
                    <span className="mt-1 w-1 h-1 rounded-full bg-violet-300 shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
            </div>

            {/* Arrow */}
            <div className="flex items-center justify-center sm:flex-col gap-1 sm:gap-0 px-1">
              <div className="hidden sm:block w-px flex-1 bg-zinc-100" />
              <div className="flex items-center gap-1.5 sm:flex-col sm:items-center">
                <ArrowRight className="w-4 h-4 text-zinc-300 sm:hidden" />
                <div className="sm:rotate-90">
                  <ArrowRight className="w-4 h-4 text-zinc-300 hidden sm:block" />
                </div>
                <span className="text-[10px] text-zinc-400 font-medium whitespace-nowrap">Notion handoff</span>
              </div>
              <div className="hidden sm:block w-px flex-1 bg-zinc-100" />
            </div>

            {/* Content Agent box */}
            <div className="flex-1 border border-zinc-100 rounded-xl p-5">
              <div className="flex items-center gap-2 mb-3">
                <div className="w-6 h-6 rounded-md bg-emerald-50 flex items-center justify-center">
                  <FileText className="w-3.5 h-3.5 text-emerald-500" />
                </div>
                <span className="text-sm font-semibold">Content Agent</span>
                <span className="text-[10px] bg-zinc-100 text-zinc-400 px-1.5 py-0.5 rounded font-medium ml-auto">Daily</span>
              </div>
              <ul className="space-y-1.5">
                {["Picks up SEO briefs from Notion", "Writes new blog articles from gap keywords", "Rewrites pages from improvement briefs", "Publishes LinkedIn, Reddit, newsletter, Twitter", "Marks tasks done, notifies via Slack"].map((item) => (
                  <li key={item} className="flex items-start gap-2 text-xs text-zinc-500">
                    <span className="mt-1 w-1 h-1 rounded-full bg-emerald-300 shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Handoff detail */}
          <div className="mt-6 border border-zinc-100 rounded-xl overflow-hidden divide-y divide-zinc-100">
            <div className="grid grid-cols-3 gap-4 px-5 py-3 bg-zinc-50">
              <span className="text-[10px] uppercase tracking-widest text-zinc-400 font-semibold">Type</span>
              <span className="text-[10px] uppercase tracking-widest text-zinc-400 font-semibold">SEO agent triggers when</span>
              <span className="text-[10px] uppercase tracking-widest text-zinc-400 font-semibold">Content agent executes</span>
            </div>
            {[
              { type: "New page",     trigger: "Gap keyword · volume > 300 · difficulty < 60", action: "Writes a new blog article" },
              { type: "Improve page", trigger: "Existing page scoring below threshold",         action: "Rewrites using improvement brief" },
              { type: "Competitor",   trigger: "--competitor flag or manual trigger",            action: "Writes OutX vs [Competitor] page" },
            ].map((row) => (
              <div key={row.type} className="grid grid-cols-3 gap-4 px-5 py-4 hover:bg-zinc-50 transition-colors">
                <span className="text-sm font-medium text-zinc-900">{row.type}</span>
                <span className="text-xs text-zinc-500 leading-relaxed">{row.trigger}</span>
                <span className="text-xs font-medium text-violet-600">{row.action}</span>
              </div>
            ))}
          </div>
        </section>

        {/* Divider */}
        <div className="border-t border-zinc-100" />

        {/* SEO Agent capabilities */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">SEO Agent</p>
          <h2 className="text-xl font-bold mb-8">Five-phase weekly audit</h2>
          <div className="border border-zinc-100 rounded-xl overflow-hidden divide-y divide-zinc-100 mb-8">
            {[
              { phase: "Phase 1", title: "Ranked keyword pull",         desc: "DataForSEO returns all keywords outx.ai ranks for. Filters to position 4–15, volume ≥ 100 — the keywords closest to winning." },
              { phase: "Phase 2", title: "Meta rewrites",               desc: "Fetches current title and description for each underperforming URL. Claude rewrites to match intent and improve CTR. Saved to Notion." },
              { phase: "Phase 3", title: "Keyword gap analysis",        desc: "Domain intersection against 5 competitors. Enriched with difficulty and intent. HIGH priority gaps handed off to the content agent." },
              { phase: "Phase 4", title: "Page analysis + improvement", desc: "Deep audit of top 3 underperforming pages. Fetches full page text and live SERP competitors. Produces a full improvement brief." },
              { phase: "Phase 5", title: "AEO audit",                   desc: "Checks LLM mention data for 8 target keywords. Scores AI visibility, identifies who's cited instead of OutX, prescribes actions." },
            ].map((row) => (
              <div key={row.phase} className="flex gap-6 px-5 py-5 hover:bg-zinc-50 transition-colors">
                <span className="text-xs font-mono text-zinc-400 w-16 shrink-0 pt-0.5">{row.phase}</span>
                <div>
                  <p className="text-sm font-semibold text-zinc-900 mb-1">{row.title}</p>
                  <p className="text-xs text-zinc-500 leading-relaxed">{row.desc}</p>
                </div>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[
              { icon: <Search className="w-4 h-4 text-violet-500" />,       title: "Keyword Gap Analysis",       desc: "Finds every keyword Brandwatch, PhantomBuster, and Expandi rank for that OutX doesn't. Sorted by volume, difficulty, and intent." },
              { icon: <FileEdit className="w-4 h-4 text-sky-500" />,        title: "Meta Title Rewrites",        desc: "Identifies underperforming pages (position 4–15). Rewrites titles and descriptions to match intent and lift CTR." },
              { icon: <BarChart2 className="w-4 h-4 text-emerald-500" />,   title: "Page Analysis",              desc: "Scores each page across on-page SEO, content quality, technical elements, and GEO readiness. Flags critical issues first." },
              { icon: <Brain className="w-4 h-4 text-orange-500" />,        title: "Content Improvement Briefs", desc: "Fetches the actual page text and top 5 SERP competitors. Writes a full brief: diagnosis, H2 structure, content gaps, FAQs, word count target." },
              { icon: <Link2 className="w-4 h-4 text-rose-500" />,          title: "AEO / AI Visibility",        desc: "Checks OutX's citation rate in ChatGPT and Perplexity for 8 target keywords. Prescribes Reddit, llms.txt, and YouTube actions." },
              { icon: <AlertTriangle className="w-4 h-4 text-amber-500" />, title: "Cannibalization Check",      desc: "Finds keywords where two OutX pages compete. Recommends the right fix: merge, 301 redirect, or differentiate." },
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

        {/* Content Agent capabilities */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">Content Agent</p>
          <h2 className="text-xl font-bold mb-8">What runs, and when</h2>

          <div className="border border-zinc-100 rounded-xl overflow-hidden divide-y divide-zinc-100 mb-8">
            {[
              { day: "Monday",    content: "Newsletter + 10 Reddit comments"          },
              { day: "Tuesday",   content: "LinkedIn post + Blog article"              },
              { day: "Wednesday", content: "Twitter post + Reddit post"                },
              { day: "Thursday",  content: "LinkedIn Pulse article + 10 Reddit comments" },
              { day: "Friday",    content: "Blog article + Twitter post"               },
              { day: "Saturday",  content: "Weekly analysis report",  dim: true        },
              { day: "Sunday",    content: "SEO audit runs",          dim: true        },
            ].map((row) => (
              <div key={row.day} className="flex items-center gap-6 px-5 py-3.5 hover:bg-zinc-50 transition-colors">
                <span className="text-sm text-zinc-400 w-24 shrink-0">{row.day}</span>
                <span className={`text-sm ${row.dim ? "text-zinc-400" : "text-zinc-900"}`}>{row.content}</span>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[
              { icon: <Linkedin className="w-4 h-4 text-blue-500" />,        title: "LinkedIn Posts",        desc: "CTA posts on odd weeks, thought leadership on even weeks. Hook-first, algorithm-aware, brand-voice enforced." },
              { icon: <FileText className="w-4 h-4 text-emerald-500" />,     title: "Blog Articles",         desc: "1,200–2,500 word SEO-optimised articles. Triggered by the weekly calendar or directly by the SEO agent." },
              { icon: <MessageSquare className="w-4 h-4 text-orange-500" />, title: "Reddit Comments × 10",  desc: "Finds 10 live threads matching OutX keywords. Selects a brand personality per thread. Value-first comments." },
              { icon: <Mail className="w-4 h-4 text-violet-500" />,          title: "Newsletter",            desc: "Alternates weekly: The Signal (curated insights) and The Playbook (one tactical deep-dive)." },
              { icon: <Twitter className="w-4 h-4 text-sky-500" />,          title: "Twitter / X",           desc: "One sharp idea, 280 chars. Direct, slightly contrarian. Runs Wednesday and Friday." },
              { icon: <Linkedin className="w-4 h-4 text-blue-400" />,        title: "LinkedIn Pulse",        desc: "600–1,000 word founder-voice articles. One lesson, one experience, one framework. Every Thursday." },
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

        {/* Stack */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-8">Stack</p>
          <div className="grid grid-cols-2 gap-8">
            {/* SEO Agent stack */}
            <div>
              <p className="text-xs font-semibold text-zinc-400 mb-4 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-violet-400 inline-block" />
                SEO Agent
              </p>
              <div className="grid grid-cols-2 gap-4">
                {[
                  { label: "Language", value: "Python 3"    },
                  { label: "LLM",      value: "Claude Haiku"},
                  { label: "SEO data", value: "DataForSEO"  },
                  { label: "Output",   value: "Notion"      },
                  { label: "Deploy",   value: "Railway"     },
                  { label: "Schedule", value: "Weekly cron" },
                ].map((t) => (
                  <div key={t.label}>
                    <p className="text-[10px] uppercase tracking-widest text-zinc-400 mb-1">{t.label}</p>
                    <p className="text-sm font-semibold text-zinc-700">{t.value}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Content Agent stack */}
            <div>
              <p className="text-xs font-semibold text-zinc-400 mb-4 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400 inline-block" />
                Content Agent
              </p>
              <div className="grid grid-cols-2 gap-4">
                {[
                  { label: "Language", value: "Python 3"    },
                  { label: "LLM",      value: "Claude Haiku"},
                  { label: "API",      value: "OpenRouter"  },
                  { label: "Output",   value: "Notion"      },
                  { label: "Deploy",   value: "Railway"     },
                  { label: "Cron",     value: "Daily 12pm"  },
                ].map((t) => (
                  <div key={t.label}>
                    <p className="text-[10px] uppercase tracking-widest text-zinc-400 mb-1">{t.label}</p>
                    <p className="text-sm font-semibold text-zinc-700">{t.value}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* Clone CTA */}
        <section className="pb-24">
          <div className="border border-zinc-100 rounded-2xl px-8 py-12 text-center">
            <h3 className="text-lg font-bold mb-2">Run it yourself</h3>
            <p className="text-sm text-zinc-500 mb-5 max-w-sm mx-auto">
              Clone the repo. Add your DataForSEO, Notion, and OpenRouter credentials. Deploy both agents to Railway.
            </p>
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
        <span className="text-xs text-zinc-400">OutX Agents · OutX.AI</span>
        <a href={GITHUB_URL} target="_blank" rel="noopener noreferrer" className="text-xs text-zinc-400 hover:text-zinc-600 transition-colors flex items-center gap-1">
          <Github className="w-3 h-3" /> {GITHUB_URL.replace("https://github.com/", "github.com/")}
        </a>
      </footer>
    </div>
  );
}
