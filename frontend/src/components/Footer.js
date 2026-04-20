import Link from "next/link";

export default function Footer() {
  return (
    <footer className="border-t border-[var(--color-border)] bg-[var(--color-bg)]">
      <div className="max-w-6xl mx-auto px-5 py-8">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2 text-sm text-[var(--color-text-muted)]">
            <div className="w-5 h-5 rounded bg-[var(--color-accent)] flex items-center justify-center">
              <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="3"><circle cx="12" cy="12" r="10"/></svg>
            </div>
            <span>DermSight AI © {new Date().getFullYear()}</span>
          </div>

          <div className="flex items-center gap-6">
            <Link href="/about" className="text-xs text-[var(--color-text-muted)] hover:text-[var(--color-text-secondary)] transition-colors">
              About
            </Link>
            <Link href="/analyze" className="text-xs text-[var(--color-text-muted)] hover:text-[var(--color-text-secondary)] transition-colors">
              Analyze
            </Link>
          </div>
        </div>

        <div className="mt-5 pt-5 border-t border-[var(--color-border)]">
          <p className="text-[11px] leading-relaxed text-[var(--color-text-muted)] text-center max-w-2xl mx-auto">
            ⚠️ DermSight AI is an AI-powered skin health assistant. It is NOT a medical diagnosis tool.
            Results are AI-generated estimations and should never replace professional medical advice.
            Always consult a qualified dermatologist or healthcare provider for proper diagnosis and treatment.
          </p>
        </div>
      </div>
    </footer>
  );
}
