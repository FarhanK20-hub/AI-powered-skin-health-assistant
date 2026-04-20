export default function TrustBadges() {
  const badges = [
    {
      icon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0110 0v4"/></svg>
      ),
      label: "Privacy-First",
      desc: "Images processed locally, never stored",
    },
    {
      icon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
      ),
      label: "AI-Assisted",
      desc: "Trained on medical skin datasets",
    },
    {
      icon: (
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><path d="M12 8v4l3 3"/></svg>
      ),
      label: "Instant Results",
      desc: "Analysis in under 5 seconds",
    },
  ];

  return (
    <div className="flex flex-col sm:flex-row items-center justify-center gap-4 sm:gap-8">
      {badges.map((badge, idx) => (
        <div
          key={idx}
          className="flex items-center gap-3 animate-fade-in-up"
          style={{ animationDelay: `${0.3 + idx * 0.1}s`, opacity: 0, animationFillMode: "forwards" }}
        >
          <div className="w-9 h-9 rounded-lg bg-[var(--color-accent-soft)] text-[var(--color-accent)] flex items-center justify-center">
            {badge.icon}
          </div>
          <div>
            <p className="text-[13px] font-semibold text-[var(--color-text)]">{badge.label}</p>
            <p className="text-[11px] text-[var(--color-text-muted)]">{badge.desc}</p>
          </div>
        </div>
      ))}
    </div>
  );
}
