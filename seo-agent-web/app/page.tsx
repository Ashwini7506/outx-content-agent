import { Github, ArrowUpRight, Search, FileEdit, BarChart2, Brain, Link2, AlertTriangle } from "lucide-react";

// ── Replace these with your real URLs ────────────────────────────────────────
const GITHUB_URL = "https://github.com/outx-ai/seo-agent";
const VIDEO_URL  = "https://www.loom.com/embed/YOUR_LOOM_ID"; // paste your Loom embed URL here
// ─────────────────────────────────────────────────────────────────────────────

export default function Page() {
  return (
    <div className="min-h-screen flex flex-col">

      {/* Nav */}
      <nav className="flex items-center justify-between px-6 md:px-10 py-4 border-b border-zinc-100">
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold">SEOAgent</span>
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
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-4">OutX.AI · Autonomous SEO</p>
          <h1 className="text-4xl md:text-5xl font-bold tracking-tight leading-tight mb-5">
            Every lost keyword.<br />Found and fixed.
          </h1>
          <p className="text-base text-zinc-500 leading-relaxed max-w-lg mb-8">
            A weekly Python agent that audits outx.ai's search performance — finding keyword gaps, rewriting underperforming metas, analyzing pages, and handing improvement briefs directly to the content agent.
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

        {/* Capabilities */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-8">Capabilities</p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[
              { icon: <Search className="w-4 h-4 text-violet-500" />,       title: "Keyword Gap Analysis",       desc: "Finds every keyword Brandwatch, PhantomBuster, and Expandi rank for that OutX doesn't. Sorted by volume, difficulty, and intent." },
              { icon: <FileEdit className="w-4 h-4 text-sky-500" />,        title: "Meta Title Rewrites",        desc: "Identifies underperforming pages (position 4–15). Rewrites titles and descriptions to match intent and lift CTR." },
              { icon: <BarChart2 className="w-4 h-4 text-emerald-500" />,   title: "Page Analysis",              desc: "Scores each page across on-page SEO, content quality, technical elements, and GEO readiness. Flags critical issues first." },
              { icon: <Brain className="w-4 h-4 text-orange-500" />,        title: "Content Improvement Briefs", desc: "Fetches the actual page text and top 5 SERP competitors. Writes a full brief: diagnosis, H2 structure, content gaps, FAQs, word count target." },
              { icon: <Link2 className="w-4 h-4 text-rose-500" />,          title: "AEO / AI Visibility",        desc: "Checks OutX's citation rate in ChatGPT and Perplexity for 8 target keywords. Identifies gaps and prescribes Reddit, llms.txt, and YouTube actions." },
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

        {/* 5-phase audit */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">Weekly audit</p>
          <h2 className="text-xl font-bold mb-8">Five phases, every Sunday</h2>
          <div className="border border-zinc-100 rounded-xl overflow-hidden divide-y divide-zinc-100">
            {[
              { phase: "Phase 1", title: "Ranked keyword pull",         desc: "DataForSEO returns all keywords outx.ai ranks for. Filters to position 4–15 with volume ≥ 100 — the keywords close to winning." },
              { phase: "Phase 2", title: "Meta rewrites",               desc: "Fetches current title and description for each underperforming URL. Claude rewrites them to match intent and improve CTR. Saved to Notion." },
              { phase: "Phase 3", title: "Keyword gap analysis",        desc: "Domain intersection against 5 competitors. Enriched with difficulty and intent. HIGH priority gaps handed off to the content agent as blog briefs." },
              { phase: "Phase 4", title: "Page analysis + improvement", desc: "Deep audit of top 3 underperforming pages. Fetches full page text and live SERP competitors. Produces a full improvement brief, handed to the content agent." },
              { phase: "Phase 5", title: "AEO audit",                   desc: "Checks LLM mention data for 8 target keywords. Scores AI visibility, identifies who's cited instead of OutX, and produces a prioritised action plan." },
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
        </section>

        {/* Divider */}
        <div className="border-t border-zinc-100" />

        {/* Handoff */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-2">Integration</p>
          <h2 className="text-xl font-bold mb-4">Hands off to the content agent automatically</h2>
          <p className="text-sm text-zinc-500 leading-relaxed mb-8 max-w-lg">
            After every audit, high-priority keyword gaps and page improvement briefs are written into the shared Notion Content Calendar. The content agent picks them up the next morning and executes without any manual step.
          </p>
          <div className="border border-zinc-100 rounded-xl overflow-hidden divide-y divide-zinc-100">
            {[
              { type: "New page",        trigger: "Gap with volume > 300, difficulty < 60",  action: "Content agent writes a new blog article" },
              { type: "Improve page",    trigger: "Existing page scoring below threshold",    action: "Content agent rewrites using the improvement brief" },
              { type: "Competitor page", trigger: "--competitor flag or manual trigger",      action: "Content agent writes OutX vs [Competitor] page" },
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

        {/* Stack */}
        <section className="py-16">
          <p className="text-xs font-semibold uppercase tracking-widest text-zinc-400 mb-8">Stack</p>
          <div className="grid grid-cols-4 gap-6 text-center">
            {[
              { label: "Language", value: "Python 3"   },
              { label: "LLM",      value: "Claude Haiku"},
              { label: "SEO data", value: "DataForSEO" },
              { label: "Output",   value: "Notion"     },
              { label: "Deploy",   value: "Railway"    },
              { label: "Schedule", value: "Weekly cron"},
              { label: "Skills",   value: "7 prompts"  },
              { label: "Handoff",  value: "Automatic"  },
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
            <p className="text-sm text-zinc-500 mb-5 max-w-sm mx-auto">Clone the repo, add your DataForSEO and Notion credentials, deploy to Railway. Runs every Sunday automatically.</p>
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
        <span className="text-xs text-zinc-400">SEOAgent · OutX.AI</span>
        <a href={GITHUB_URL} target="_blank" rel="noopener noreferrer" className="text-xs text-zinc-400 hover:text-zinc-600 transition-colors flex items-center gap-1">
          <Github className="w-3 h-3" /> github.com/outx-ai/seo-agent
        </a>
      </footer>
    </div>
  );
}
