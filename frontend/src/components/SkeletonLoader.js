export default function SkeletonLoader() {
  return (
    <div className="space-y-6 animate-pulse">
      {/* Risk gauge skeleton */}
      <div className="flex flex-col items-center gap-3">
        <div className="w-52 h-28 rounded-xl bg-[var(--color-bg-muted)]" />
        <div className="w-28 h-8 rounded-full bg-[var(--color-bg-muted)]" />
      </div>

      {/* Condition cards skeleton */}
      <div className="space-y-3">
        <div className="h-3 w-32 rounded bg-[var(--color-bg-muted)]" />
        {[1, 2, 3].map((i) => (
          <div key={i} className="p-4 rounded-xl border border-[var(--color-border)] bg-[var(--color-bg-subtle)]">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-8 h-8 rounded-lg bg-[var(--color-bg-muted)]" />
              <div className="h-4 w-36 rounded bg-[var(--color-bg-muted)]" />
              <div className="ml-auto h-4 w-12 rounded bg-[var(--color-bg-muted)]" />
            </div>
            <div className="h-1.5 rounded-full bg-[var(--color-bg-muted)]" />
            <div className="mt-3 space-y-2">
              <div className="h-3 w-full rounded bg-[var(--color-bg-muted)]" />
              <div className="h-3 w-3/4 rounded bg-[var(--color-bg-muted)]" />
            </div>
          </div>
        ))}
      </div>

      {/* Care section skeleton */}
      <div className="space-y-2">
        <div className="h-3 w-40 rounded bg-[var(--color-bg-muted)]" />
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-12 rounded-lg bg-[var(--color-bg-muted)]" />
        ))}
      </div>
    </div>
  );
}
