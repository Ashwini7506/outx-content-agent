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
} from "lucide-react";

const GITHUB_URL = "https://github.com/Ashwini7506/outx-content-agent";
const VIDEO_URL  = "https://www.loom.com/embed/d8870ecd272c40e1b5b9b6601e643c8d";

export default function Page() {
  return (
    <div className="min-h-screen flex flex-col" style={{ backgroundColor: "#F7F4EF" }}>

      {/* Nav */}
      <nav className="flex items-center justify-between px-8 md:px-12 py-5">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold text-zinc-900">● OutX Agents</span>
        </div>
        <div className="hidden md:flex items-center gap-8 absolute left-1/2 -translate-x-1/2">
          <a href="#seo" className="text-sm text-zinc-500 hover:text-zinc-900 transition-colors">SEO Agent</a>
          <a href="#content" className="text-sm text-zinc-500 hover:text-zinc-900 transition-colors">Content Agent</a>
          <a href="#loop" className="text-sm text-zinc-500 hover:text-zinc-900 transition-colors">The Loop</a>
          <a href="#stack" className="text-sm text-zinc-500 hover:text-zinc-900 transition-colors">Stack</a>
        </div>
        <a
          href={GITHUB_URL}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-2 bg-zinc-900 hover:bg-zinc-700 text-white text-sm font-medium px-4 py-2 rounded-full transition-colors"
        >
          <Github className="w-3.5 h-3.5" />
          GitHub
        </a>
      </nav>

      <main className="flex-1 w-full">

        {/* Hero */}
        <section className="flex flex-col items-center text-center pt-24 pb-16 px-6">
          {/* Badge */}
          <div className="flex items-center gap-2 border border-zinc-300 rounded-full px-4 py-1.5 mb-10">
            <span className="w-1.5 h-1.5 rounded-full bg-blue-500 inline-block" />
            <span className="text-xs font-medium text-zinc-600 tracking-wide uppercase">OutX.AI — Autonomous Marketing</span>
          </div>

          {/* Headline */}
          <h1 className="text-5xl md:text-7xl font-bold tracking-tight leading-tight mb-6 max-w-3xl">
            Two agents.<br />
            <span className="text-blue-600">Zero manual work.</span>
          </h1>

          <p className="text-base md:text-lg text-zinc-500 leading-relaxed max-w-xl mb-10">
            A weekly SEO agent audits rankings and hands off briefs to a daily content agent — which writes and publishes across six channels automatically.
          </p>

          {/* CTAs */}
          <div className="flex items-center gap-3">
            <a
              href={GITHUB_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-zinc-900 hover:bg-zinc-700 text-white text-sm font-medium transition-colors"
            >
              <Github className="w-4 h-4" />
              Clone the repo
            </a>
            <a
              href={`${GITHUB_URL}#readme`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 px-6 py-3 rounded-full border border-zinc-300 hover:border-zinc-400 bg-white text-sm font-medium text-zinc-700 transition-colors"
            >
              README <ArrowUpRight className="w-3.5 h-3.5" />
            </a>
          </div>
        </section>

        {/* Video */}
        <section className="px-6 md:px-16 pb-24 max-w-5xl mx-auto w-full">
          <div className="aspect-video w-full rounded-2xl overflow-hidden border border-zinc-200 shadow-sm bg-zinc-100">
            <iframe src={VIDEO_URL} className="w-full h-full" allowFullScreen />
          </div>
          <p className="text-xs text-zinc-400 mt-3 text-center">Watch how both agents work together end-to-end</p>
        </section>

        {/* The Loop */}
        <section id="loop" className="max-w-4xl mx-auto px-6 pb-24">
          <div className="text-center mb-12">
            <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">How it works</p>
            <h2 className="text-3xl font-bold">The loop</h2>
          </div>

          <div className="flex flex-col md:flex-row items-stretch gap-4">
            {/* SEO Agent */}
            <div className="flex-1 bg-white rounded-2xl p-6 border border-zinc-200 shadow-sm">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-7 h-7 rounded-lg bg-violet-50 flex items-center justify-center">
                  <Search className="w-4 h-4 text-violet-500" />
                </div>
                <span className="text-sm font-semibold">SEO Agent</span>
                <span className="text-[10px] bg-zinc-100 text-zinc-400 px-2 py-0.5 rounded-full font-medium ml-auto">Every Sunday</span>
              </div>
              <ul className="space-y-2">
                {[
                  "Pulls ranked keywords (position 4–15)",
                  "Rewrites underperforming meta titles",
                  "Finds keyword gaps vs competitors",
                  "Scores and briefs weak pages",
                  "Checks LLM / AEO visibility",
                ].map((item) => (
                  <li key={item} className="flex items-start gap-2 text-xs text-zinc-500">
                    <span className="mt-1.5 w-1 h-1 rounded-full bg-violet-400 shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
            </div>

            {/* Arrow */}
            <div className="flex items-center justify-center">
              <div className="flex flex-col items-center gap-1 md:flex-row">
                <div className="hidden md:block h-px w-8 bg-zinc-200" />
                <div className="flex flex-col items-center gap-1">
                  <span className="text-[10px] text-zinc-400 font-medium whitespace-nowrap">Notion handoff</span>
                  <div className="text-zinc-300 text-lg">→</div>
                </div>
                <div className="hidden md:block h-px w-8 bg-zinc-200" />
              </div>
            </div>

            {/* Content Agent */}
            <div className="flex-1 bg-white rounded-2xl p-6 border border-zinc-200 shadow-sm">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-7 h-7 rounded-lg bg-emerald-50 flex items-center justify-center">
                  <FileText className="w-4 h-4 text-emerald-500" />
                </div>
                <span className="text-sm font-semibold">Content Agent</span>
                <span className="text-[10px] bg-zinc-100 text-zinc-400 px-2 py-0.5 rounded-full font-medium ml-auto">Daily</span>
              </div>
              <ul className="space-y-2">
                {[
                  "Picks up SEO briefs from Notion",
                  "Writes new blog articles from gap keywords",
                  "Rewrites pages from improvement briefs",
                  "Publishes LinkedIn, Reddit, newsletter, Twitter",
                  "Marks tasks done, notifies via Slack",
                ].map((item) => (
                  <li key={item} className="flex items-start gap-2 text-xs text-zinc-500">
                    <span className="mt-1.5 w-1 h-1 rounded-full bg-emerald-400 shrink-0" />
                    {item}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Handoff table */}
          <div className="mt-6 bg-white rounded-2xl border border-zinc-200 overflow-hidden shadow-sm divide-y divide-zinc-100">
            <div className="grid grid-cols-3 gap-4 px-6 py-3 bg-zinc-50">
              <span className="text-[10px] uppercase tracking-widest text-zinc-400 font-semibold">Type</span>
              <span className="text-[10px] uppercase tracking-widest text-zinc-400 font-semibold">Triggers when</span>
              <span className="text-[10px] uppercase tracking-widest text-zinc-400 font-semibold">Content agent executes</span>
            </div>
            {[
              { type: "New page",     trigger: "Gap keyword · volume > 300 · difficulty < 60", action: "Writes a new blog article" },
              { type: "Improve page", trigger: "Existing page scoring below threshold",         action: "Rewrites using improvement brief" },
              { type: "Competitor",   trigger: "--competitor flag or manual trigger",            action: "Writes OutX vs [Competitor] page" },
            ].map((row) => (
              <div key={row.type} className="grid grid-cols-3 gap-4 px-6 py-4 hover:bg-zinc-50 transition-colors">
                <span className="text-sm font-medium text-zinc-900">{row.type}</span>
                <span className="text-xs text-zinc-500 leading-relaxed">{row.trigger}</span>
                <span className="text-xs font-medium text-blue-600">{row.action}</span>
              </div>
            ))}
          </div>
        </section>

        {/* SEO Agent */}
        <section id="seo" className="max-w-4xl mx-auto px-6 pb-24">
          <div className="text-center mb-12">
            <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">SEO Agent</p>
            <h2 className="text-3xl font-bold">Five-phase weekly audit</h2>
          </div>

          <div className="bg-white rounded-2xl border border-zinc-200 overflow-hidden shadow-sm divide-y divide-zinc-100 mb-6">
            {[
              { phase: "01", title: "Ranked keyword pull",         desc: "DataForSEO returns all keywords outx.ai ranks for. Filters to position 4–15, volume ≥ 100 — the keywords closest to winning." },
              { phase: "02", title: "Meta rewrites",               desc: "Fetches current title and description for each underperforming URL. Claude rewrites to match intent and improve CTR. Saved to Notion." },
              { phase: "03", title: "Keyword gap analysis",        desc: "Domain intersection against 5 competitors. Enriched with difficulty and intent. HIGH priority gaps handed off to the content agent." },
              { phase: "04", title: "Page analysis + improvement", desc: "Deep audit of top 3 underperforming pages. Fetches full page text and live SERP competitors. Produces a full improvement brief." },
              { phase: "05", title: "AEO audit",                   desc: "Checks LLM mention data for 8 target keywords. Scores AI visibility, identifies who's cited instead of OutX, prescribes actions." },
            ].map((row) => (
              <div key={row.phase} className="flex gap-6 px-6 py-5 hover:bg-zinc-50 transition-colors">
                <span className="text-xs font-mono text-zinc-300 w-8 shrink-0 pt-0.5">{row.phase}</span>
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
              <div key={f.title} className="flex gap-4 p-5 rounded-2xl bg-white border border-zinc-200 hover:border-zinc-300 transition-colors shadow-sm">
                <div className="mt-0.5 shrink-0">{f.icon}</div>
                <div>
                  <p className="text-sm font-semibold text-zinc-900 mb-1">{f.title}</p>
                  <p className="text-xs text-zinc-500 leading-relaxed">{f.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Content Agent */}
        <section id="content" className="max-w-4xl mx-auto px-6 pb-24">
          <div className="text-center mb-12">
            <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">Content Agent</p>
            <h2 className="text-3xl font-bold">What runs, and when</h2>
          </div>

          <div className="bg-white rounded-2xl border border-zinc-200 overflow-hidden shadow-sm divide-y divide-zinc-100 mb-6">
            {[
              { day: "Monday",    content: "Newsletter + 10 Reddit comments"             },
              { day: "Tuesday",   content: "LinkedIn post + Blog article"                },
              { day: "Wednesday", content: "Twitter post + Reddit post"                  },
              { day: "Thursday",  content: "LinkedIn Pulse article + 10 Reddit comments" },
              { day: "Friday",    content: "Blog article + Twitter post"                 },
              { day: "Saturday",  content: "Weekly analysis report",  dim: true          },
              { day: "Sunday",    content: "SEO audit runs",          dim: true          },
            ].map((row) => (
              <div key={row.day} className="flex items-center gap-6 px-6 py-4 hover:bg-zinc-50 transition-colors">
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
              <div key={f.title} className="flex gap-4 p-5 rounded-2xl bg-white border border-zinc-200 hover:border-zinc-300 transition-colors shadow-sm">
                <div className="mt-0.5 shrink-0">{f.icon}</div>
                <div>
                  <p className="text-sm font-semibold text-zinc-900 mb-1">{f.title}</p>
                  <p className="text-xs text-zinc-500 leading-relaxed">{f.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Stack */}
        <section id="stack" className="max-w-4xl mx-auto px-6 pb-24">
          <div className="text-center mb-12">
            <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">Stack</p>
            <h2 className="text-3xl font-bold">Built with</h2>
          </div>
          <div className="grid grid-cols-2 gap-6">
            <div className="bg-white rounded-2xl border border-zinc-200 p-6 shadow-sm">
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
                    <p className="text-[10px] uppercase tracking-widest text-zinc-400 mb-0.5">{t.label}</p>
                    <p className="text-sm font-semibold text-zinc-700">{t.value}</p>
                  </div>
                ))}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-zinc-200 p-6 shadow-sm">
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
                    <p className="text-[10px] uppercase tracking-widest text-zinc-400 mb-0.5">{t.label}</p>
                    <p className="text-sm font-semibold text-zinc-700">{t.value}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* CTA */}
        <section className="max-w-4xl mx-auto px-6 pb-24">
          <div className="bg-zinc-900 rounded-3xl px-8 py-14 text-center">
            <h3 className="text-2xl font-bold text-white mb-3">Run it yourself</h3>
            <p className="text-sm text-zinc-400 mb-6 max-w-sm mx-auto">Clone the repo, add your DataForSEO, Notion, and OpenRouter credentials, deploy both agents to Railway.</p>
            <code className="block bg-zinc-800 border border-zinc-700 rounded-xl px-5 py-3 text-sm text-zinc-300 font-mono mb-6 inline-block">
              git clone {GITHUB_URL}
            </code>
            <br />
            <a
              href={GITHUB_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-white hover:bg-zinc-100 text-zinc-900 text-sm font-medium transition-colors"
            >
              <Github className="w-4 h-4" /> View on GitHub
            </a>
          </div>
        </section>
      </main>

      <footer className="px-8 md:px-12 py-5 flex items-center justify-between border-t border-zinc-200">
        <span className="text-xs text-zinc-400">● OutX Agents · OutX.AI</span>
        <a href={GITHUB_URL} target="_blank" rel="noopener noreferrer" className="text-xs text-zinc-400 hover:text-zinc-600 transition-colors flex items-center gap-1">
          <Github className="w-3 h-3" /> github.com/Ashwini7506/outx-content-agent
        </a>
      </footer>
    </div>
  );
}
