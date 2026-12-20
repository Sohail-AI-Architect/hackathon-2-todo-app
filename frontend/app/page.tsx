import Link from "next/link";
import { ArrowRight, CheckCircle2, MessageSquare, Shield, Sparkles, BarChart3 } from "lucide-react";
import { ThemeToggle } from "@/components/providers/theme-toggle";

const features = [
  { icon: CheckCircle2, title: "Task clarity", desc: "Capture, edit, and complete tasks with a clean, focused workflow." },
  { icon: BarChart3, title: "Progress insight", desc: "See what is done and what needs attention with simple analytics." },
  { icon: MessageSquare, title: "AI assistant", desc: "Manage tasks in natural language with the built-in chat assistant." },
  { icon: Shield, title: "Private by design", desc: "Authenticated sessions keep your personal workspace secure." },
];

export default function Home() {
  return (
    <main className="min-h-screen px-4 pb-16 pt-6 sm:px-8">
      <div className="mx-auto flex w-full max-w-7xl items-center justify-between gap-4 py-4">
        <Link href="/" className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[var(--border-strong)] bg-[var(--gold-soft)] text-[var(--gold)] font-semibold">T</div>
          <div>
            <div className="text-lg font-semibold tracking-tight text-[var(--text)]">TaskFlow</div>
            <div className="text-[10px] uppercase tracking-[0.24em] text-[var(--muted)]">AI Todo Workspace</div>
          </div>
        </Link>
        <div className="flex items-center gap-3">
          <Link href="/login" className="hidden sm:inline-flex text-sm text-[var(--muted)] hover:text-[var(--text)]">Sign in</Link>
          <ThemeToggle />
          <Link href="/signup" className="btn-primary !px-4 !py-2.5 text-sm">Get started <ArrowRight className="size-4" /></Link>
        </div>
      </div>

      <section className="mx-auto grid w-full max-w-7xl gap-10 pb-10 pt-10 lg:grid-cols-[1.1fr_.9fr] lg:items-end lg:pt-16">
        <div>
          <p className="inline-flex items-center gap-2 rounded-full border border-[var(--border-strong)] bg-[var(--gold-soft)] px-4 py-1.5 text-[11px] font-semibold uppercase tracking-[0.2em] text-[var(--gold)]">
            <Sparkles className="size-3.5" /> Premium task management
          </p>
          <h1 className="mt-6 max-w-4xl font-display text-5xl font-semibold leading-[1.02] tracking-tight text-[var(--text)] sm:text-6xl lg:text-7xl">
            Your work,
            <span className="block text-[var(--gold)]">beautifully organized.</span>
          </h1>
          <p className="mt-6 max-w-2xl text-lg leading-8 text-[var(--muted)]">
            TaskFlow brings tasks, progress, and an AI assistant into one calm workspace. Plan clearly, act faster, and finish what matters.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-4">
            <Link href="/signup" className="btn-primary">Create free workspace <ArrowRight className="size-4" /></Link>
            <Link href="/login" className="btn-secondary">Sign in</Link>
          </div>
          <div className="mt-8 flex flex-wrap gap-6 text-sm text-[var(--muted)]">
            <span className="flex items-center gap-2"><span className="h-1.5 w-1.5 rounded-full bg-[var(--gold)]" />Real task CRUD</span>
            <span className="flex items-center gap-2"><span className="h-1.5 w-1.5 rounded-full bg-[var(--gold)]" />AI chat assistant</span>
            <span className="flex items-center gap-2"><span className="h-1.5 w-1.5 rounded-full bg-[var(--gold)]" />Dark & light mode</span>
          </div>
        </div>

        <div className="glass-panel rounded-[28px] p-6 sm:p-8">
          <div className="flex items-center justify-between border-b border-[var(--border)] pb-5">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-[var(--gold)]">Today</p>
              <h2 className="mt-2 text-2xl font-semibold text-[var(--text)]">A calmer to-do list</h2>
            </div>
            <div className="rounded-full border border-[var(--border-strong)] bg-[var(--gold-soft)] px-3 py-1 text-xs font-medium text-[var(--gold)]">Live workspace</div>
          </div>
          <div className="mt-5 space-y-3">
            {["Review project priorities", "Prepare client follow-up", "Ask AI to summarize pending tasks"].map((item, i) => (
              <div key={item} className="flex items-center gap-4 rounded-2xl border border-[var(--border)] bg-[var(--surface-solid)]/60 px-4 py-4">
                <div className={`flex h-6 w-6 items-center justify-center rounded-full border ${i === 0 ? "border-[var(--gold)] bg-[var(--gold-soft)] text-[var(--gold)]" : "border-[var(--border)] text-transparent"}`}>
                  <CheckCircle2 className="size-3.5" />
                </div>
                <div className="flex-1">
                  <p className={`text-sm font-medium ${i===0 ? "text-[var(--muted)] line-through" : "text-[var(--text)]"}`}>{item}</p>
                </div>
                <span className="text-xs text-[var(--muted)]">{i===0?"Done":"Today"}</span>
              </div>
            ))}
          </div>
          <div className="mt-6 grid grid-cols-3 gap-3 border-t border-[var(--border)] pt-5">
            {[["12","Tasks"],["8","Completed"],["AI","Assistant"]].map(([v,l]) => (
              <div key={l} className="rounded-2xl bg-[var(--bg-elev)]/70 p-4 text-center">
                <div className="text-xl font-semibold text-[var(--text)]">{v}</div>
                <div className="mt-1 text-xs text-[var(--muted)]">{l}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto w-full max-w-7xl py-8">
        <div className="mb-8 flex items-end justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-[var(--gold)]">Why TaskFlow</p>
            <h2 className="mt-3 text-3xl font-semibold tracking-tight text-[var(--text)]">Everything you need, nothing noisy.</h2>
          </div>
        </div>
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {features.map((f) => (
            <div key={f.title} className="card hover:-translate-y-1 transition-transform duration-200">
              <div className="mb-4 inline-flex rounded-xl border border-[var(--border-strong)] bg-[var(--gold-soft)] p-3 text-[var(--gold)]"><f.icon className="size-5" /></div>
              <h3 className="text-lg font-semibold text-[var(--text)]">{f.title}</h3>
              <p className="mt-2 text-sm leading-6 text-[var(--muted)]">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
