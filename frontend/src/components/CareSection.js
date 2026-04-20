export default function CareSection({ recommendations, whenToSeeDoctor, riskLevel, bodyPart, duration, differentialNotes }) {
  const typeIcons = {
    do: { icon: "✓", color: "var(--color-success)", bg: "var(--color-success-soft)" },
    avoid: { icon: "✕", color: "var(--color-danger)", bg: "var(--color-danger-soft)" },
    monitor: { icon: "◉", color: "var(--color-warning)", bg: "var(--color-warning-soft)" },
  };

  // Fixed: use proper CSS color values instead of Tailwind opacity syntax
  const doctorColors = {
    Low: { border: "var(--color-success)", bg: "var(--color-success-soft)", icon: "💚" },
    Medium: { border: "var(--color-warning)", bg: "var(--color-warning-soft)", icon: "🩺" },
    High: { border: "var(--color-danger)", bg: "var(--color-danger-soft)", icon: "🏥" },
  };

  const dc = doctorColors[riskLevel] || doctorColors.Medium;

  return (
    <div className="space-y-5">
      {/* Context Badges — Body Part & Duration */}
      {(bodyPart || duration) && (
        <div className="flex flex-wrap gap-2">
          {bodyPart && (
            <span className="inline-flex items-center gap-1.5 text-[11px] font-medium px-3 py-1 rounded-full border border-[var(--color-border)] bg-[var(--color-bg-subtle)] text-[var(--color-text-secondary)]">
              📍 {bodyPart.charAt(0).toUpperCase() + bodyPart.slice(1)}
            </span>
          )}
          {duration && (
            <span className="inline-flex items-center gap-1.5 text-[11px] font-medium px-3 py-1 rounded-full border border-[var(--color-border)] bg-[var(--color-bg-subtle)] text-[var(--color-text-secondary)]">
              ⏱ {duration}
            </span>
          )}
        </div>
      )}

      {/* Differential Diagnosis Notes */}
      {differentialNotes && (
        <div className="p-4 rounded-xl border border-[var(--color-accent)]/20 bg-[var(--color-accent-soft)]">
          <div className="flex items-start gap-3">
            <span className="text-lg flex-shrink-0">🔬</span>
            <div>
              <h4 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-accent)] mb-1.5">
                Differential Reasoning
              </h4>
              <p className="text-[13px] leading-relaxed text-[var(--color-text-secondary)]">
                {differentialNotes}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Care Recommendations */}
      <div>
        <h3 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)] mb-3">
          Care Recommendations
        </h3>
        <div className="space-y-2">
          {recommendations.map((rec, idx) => {
            const t = typeIcons[rec.type] || typeIcons.do;
            return (
              <div
                key={idx}
                className="flex items-start gap-3 p-3 rounded-lg border border-[var(--color-border)] bg-[var(--color-bg-subtle)] animate-fade-in-up"
                style={{ animationDelay: `${idx * 0.08}s`, opacity: 0, animationFillMode: "forwards" }}
              >
                <div
                  className="w-5 h-5 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5 text-xs font-bold"
                  style={{ backgroundColor: t.bg, color: t.color }}
                >
                  {t.icon}
                </div>
                <p className="text-[13px] text-[var(--color-text-secondary)] leading-relaxed">
                  {rec.text}
                </p>
              </div>
            );
          })}
        </div>
      </div>

      {/* When to See a Doctor */}
      <div
        className="p-4 rounded-xl border"
        style={{ borderColor: dc.border, backgroundColor: dc.bg }}
      >
        <div className="flex items-start gap-3">
          <span className="text-lg flex-shrink-0">{dc.icon}</span>
          <div>
            <h4 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-text)] mb-1.5">
              When to See a Doctor
            </h4>
            <p className="text-[13px] leading-relaxed text-[var(--color-text-secondary)]">
              {whenToSeeDoctor}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
