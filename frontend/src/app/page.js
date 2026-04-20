import Link from "next/link";
import TrustBadges from "@/components/TrustBadges";
import Disclaimer from "@/components/Disclaimer";

export default function LandingPage() {
  return (
    <div>
      {/* ── Hero Section ──────────────────────────────────────────────── */}
      <section className="relative overflow-hidden">
        {/* Subtle background gradient */}
        <div className="absolute inset-0 bg-gradient-to-br from-[var(--color-accent-soft)] via-[var(--color-bg)] to-[var(--color-bg)] opacity-60" />
        <div className="absolute top-20 right-20 w-72 h-72 rounded-full bg-[var(--color-accent)]/5 blur-3xl" />
        <div className="absolute bottom-10 left-10 w-96 h-96 rounded-full bg-[var(--color-accent)]/3 blur-3xl" />

        <div className="relative max-w-6xl mx-auto px-5 pt-24 pb-20 text-center">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full border border-[var(--color-border)] bg-[var(--color-bg)] mb-8 animate-fade-in-up" style={{ opacity: 0, animationFillMode: "forwards" }}>
            <span className="w-2 h-2 rounded-full bg-[var(--color-success)] animate-pulse" />
            <span className="text-[12px] font-medium text-[var(--color-text-secondary)]">
              AI-Powered Skin Health Assistant
            </span>
          </div>

          {/* Headline */}
          <h1 className="text-4xl sm:text-5xl md:text-6xl font-bold tracking-tight text-[var(--color-text)] leading-[1.1] mb-6 animate-fade-in-up" style={{ animationDelay: "0.1s", opacity: 0, animationFillMode: "forwards" }}>
            Skin health insights
            <br />
            <span className="text-[var(--color-accent)]">in seconds</span>
          </h1>

          {/* Subtitle */}
          <p className="text-base sm:text-lg text-[var(--color-text-secondary)] max-w-xl mx-auto mb-10 leading-relaxed animate-fade-in-up" style={{ animationDelay: "0.2s", opacity: 0, animationFillMode: "forwards" }}>
            Upload a photo or describe your symptoms. Our AI analyzes your skin
            and provides a preliminary assessment with care recommendations.
          </p>

          {/* CTA */}
          <div className="flex items-center justify-center gap-4 mb-16 animate-fade-in-up" style={{ animationDelay: "0.25s", opacity: 0, animationFillMode: "forwards" }}>
            <Link
              href="/analyze"
              className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-[var(--color-accent)] text-white font-semibold text-sm hover:bg-[var(--color-accent-hover)] transition-all hover:shadow-lg hover:shadow-[var(--color-accent)]/20 hover:-translate-y-0.5"
            >
              Start Analysis
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
            </Link>
            <Link
              href="/about"
              className="inline-flex items-center gap-2 px-6 py-3 rounded-xl border border-[var(--color-border)] text-[var(--color-text-secondary)] font-medium text-sm hover:border-[var(--color-accent)] hover:text-[var(--color-accent)] transition-all"
            >
              How it works
            </Link>
          </div>

          {/* Trust Badges */}
          <TrustBadges />
        </div>
      </section>

      {/* ── How It Works ──────────────────────────────────────────────── */}
      <section className="max-w-6xl mx-auto px-5 py-20">
        <div className="text-center mb-14">
          <p className="text-[12px] font-semibold uppercase tracking-widest text-[var(--color-accent)] mb-3">
            How It Works
          </p>
          <h2 className="text-2xl sm:text-3xl font-bold text-[var(--color-text)]">
            Three simple steps
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[
            {
              step: "01",
              icon: (
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
              ),
              title: "Upload or describe",
              desc: "Take a photo of the affected area or describe your symptoms in plain language.",
            },
            {
              step: "02",
              icon: (
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><path d="M12 2a10 10 0 1010 10A10 10 0 0012 2z"/><path d="M12 6v6l4 2"/></svg>
              ),
              title: "AI analysis",
              desc: "Our trained neural network processes your input and identifies possible patterns in seconds.",
            },
            {
              step: "03",
              icon: (
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
              ),
              title: "Get insights",
              desc: "Receive a risk assessment, care tips, and guidance on when to consult a dermatologist.",
            },
          ].map((item, idx) => (
            <div
              key={idx}
              className="group relative p-6 rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg)] hover:border-[var(--color-accent)]/30 hover:shadow-lg hover:shadow-[var(--color-shadow)] transition-all duration-300"
            >
              <div className="text-[40px] font-bold text-[var(--color-border)] leading-none mb-4">
                {item.step}
              </div>
              <div className="w-10 h-10 rounded-lg bg-[var(--color-accent-soft)] text-[var(--color-accent)] flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                {item.icon}
              </div>
              <h3 className="text-[15px] font-semibold text-[var(--color-text)] mb-2">{item.title}</h3>
              <p className="text-[13px] text-[var(--color-text-secondary)] leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── Safety Section ────────────────────────────────────────────── */}
      <section className="max-w-3xl mx-auto px-5 pb-20">
        <Disclaimer />
      </section>
    </div>
  );
}
