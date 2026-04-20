export default function ConditionCard({ condition, index }) {
  const confidenceColor =
    condition.confidence > 60
      ? "var(--color-danger)"
      : condition.confidence > 35
      ? "var(--color-warning)"
      : "var(--color-success)";

  return (
    <div
      className="p-4 rounded-xl border border-[var(--color-border)] bg-[var(--color-bg-subtle)] hover:border-[var(--color-accent)]/30 transition-all duration-200 animate-fade-in-up"
      style={{ animationDelay: `${index * 0.1}s`, opacity: 0, animationFillMode: "forwards" }}
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <span className="text-xl">{condition.icon}</span>
          <h4 className="text-sm font-semibold text-[var(--color-text)]">
            {condition.name}
          </h4>
        </div>
        <div className="flex items-center gap-2">
          <span
            className="text-sm font-bold"
            style={{ color: confidenceColor }}
          >
            {condition.confidence}%
          </span>
          <span className="text-[10px] text-[var(--color-text-muted)]">match</span>
        </div>
      </div>

      {/* Confidence bar */}
      <div className="h-1.5 bg-[var(--color-border)] rounded-full overflow-hidden mb-3">
        <div
          className="h-full rounded-full transition-all duration-1000 ease-out"
          style={{
            width: `${condition.confidence}%`,
            backgroundColor: confidenceColor,
          }}
        />
      </div>

      {/* Description */}
      <p className="text-xs leading-relaxed text-[var(--color-text-secondary)]">
        {condition.description}
      </p>
    </div>
  );
}
