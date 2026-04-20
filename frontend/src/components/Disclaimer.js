export default function Disclaimer({ variant = "default" }) {
  const styles = {
    default: "bg-[var(--color-warning-soft)] border-[var(--color-warning)]/20 text-[var(--color-text-secondary)]",
    info: "bg-[var(--color-accent-soft)] border-[var(--color-accent)]/20 text-[var(--color-text-secondary)]",
  };

  return (
    <div className={`rounded-xl border p-4 flex gap-3 items-start ${styles[variant]}`}>
      <span className="text-lg flex-shrink-0 mt-0.5">⚠️</span>
      <div>
        <p className="text-[11px] font-semibold uppercase tracking-wider text-[var(--color-warning)] mb-1">
          Important Disclaimer
        </p>
        <p className="text-[12px] leading-relaxed">
          DermSight AI is an AI-powered skin health assistant designed to provide preliminary insights only.
          It is <strong>not</strong> a medical diagnosis tool. Results should never be treated as definitive medical
          advice. Always consult a qualified dermatologist or healthcare professional for proper diagnosis and treatment.
        </p>
      </div>
    </div>
  );
}
