"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import RiskGauge from "@/components/RiskGauge";
import ConditionCard from "@/components/ConditionCard";
import CareSection from "@/components/CareSection";
import Disclaimer from "@/components/Disclaimer";
import SkeletonLoader from "@/components/SkeletonLoader";
import { generateReport } from "@/utils/pdf";
import { getHistory } from "@/utils/history";

export default function ResultsPage() {
  const router = useRouter();
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);

  useEffect(() => {
    const raw = sessionStorage.getItem("dermsight-result");
    if (!raw) {
      router.push("/analyze");
      return;
    }
    // Small delay for loading animation effect
    const timer = setTimeout(() => {
      setResult(JSON.parse(raw));
      setHistory(getHistory());
    }, 400);
    return () => clearTimeout(timer);
  }, [router]);

  if (!result) {
    return (
      <div className="max-w-3xl mx-auto px-5 py-12">
        <SkeletonLoader />
      </div>
    );
  }

  // Determine analysis mode display text
  const modeText = {
    combined: "Image + Symptoms",
    image: "Image only",
    symptoms: "Symptoms only",
    rejected: "Image rejected",
  };

  return (
    <div className="max-w-3xl mx-auto px-5 py-12">
      {/* Header */}
      <div className="flex items-start justify-between mb-8 animate-fade-in-up" style={{ opacity: 0, animationFillMode: "forwards" }}>
        <div>
          <p className="text-[12px] font-semibold uppercase tracking-widest text-[var(--color-accent)] mb-2">
            Step 02 — Results
          </p>
          <h1 className="text-2xl sm:text-3xl font-bold text-[var(--color-text)]">
            Your analysis
          </h1>
          <p className="text-xs text-[var(--color-text-muted)] mt-1">
            Analysis mode: {modeText[result.analysisMode] || result.analysisMode}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowHistory(!showHistory)}
            className="text-xs px-3 py-1.5 rounded-lg border border-[var(--color-border)] text-[var(--color-text-muted)] hover:text-[var(--color-text-secondary)] hover:border-[var(--color-accent)]/30 transition-all"
          >
            📋 History ({history.length})
          </button>
          <button
            onClick={() => generateReport(result)}
            className="text-xs px-3 py-1.5 rounded-lg border border-[var(--color-border)] text-[var(--color-text-muted)] hover:text-[var(--color-text-secondary)] hover:border-[var(--color-accent)]/30 transition-all"
          >
            📄 Download Report
          </button>
        </div>
      </div>

      {/* Image Rejected Banner */}
      {result.imageRejected && (
        <div className="mb-6 p-4 rounded-xl border border-[var(--color-warning)]/30 bg-[var(--color-warning-soft)] animate-scale-in">
          <div className="flex items-start gap-3">
            <span className="text-2xl flex-shrink-0">📷</span>
            <div>
              <h3 className="text-sm font-semibold text-[var(--color-text)] mb-1">
                Image Could Not Be Analyzed
              </h3>
              <p className="text-[13px] text-[var(--color-text-secondary)] leading-relaxed mb-3">
                {result.rejectionReason}
              </p>
              <div className="grid grid-cols-2 gap-2">
                {[
                  "Use natural daylight",
                  "Focus on the affected area",
                  "Include surrounding skin",
                  "Hold camera 6-12 inches away",
                ].map((tip, idx) => (
                  <div key={idx} className="flex items-center gap-1.5 text-[11px] text-[var(--color-text-secondary)]">
                    <span className="text-[var(--color-success)]">✓</span>
                    {tip}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Session History Panel */}
      {showHistory && history.length > 0 && (
        <div className="mb-6 p-4 rounded-xl border border-[var(--color-border)] bg-[var(--color-bg-subtle)] animate-scale-in">
          <h3 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)] mb-3">
            Session History
          </h3>
          <div className="space-y-2">
            {history.map((h, idx) => {
              const riskColors = { Low: "var(--color-success)", Medium: "var(--color-warning)", High: "var(--color-danger)" };
              return (
                <div key={h.id} className="flex items-center justify-between text-xs p-2 rounded-lg bg-[var(--color-bg)]">
                  <div className="flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full" style={{ backgroundColor: riskColors[h.riskLevel] }} />
                    <span className="text-[var(--color-text-secondary)]">{h.topCondition}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span style={{ color: riskColors[h.riskLevel] }} className="font-medium">{h.riskLevel} · {h.riskScore}%</span>
                    <span className="text-[var(--color-text-muted)]">
                      {new Date(h.timestamp).toLocaleTimeString()}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Risk Gauge */}
      <div className="p-6 rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg-subtle)] mb-6 animate-fade-in-up" style={{ animationDelay: "0.1s", opacity: 0, animationFillMode: "forwards" }}>
        <RiskGauge riskLevel={result.riskLevel} riskScore={result.riskScore} />
        <p className="text-center text-[13px] text-[var(--color-text-secondary)] mt-4 max-w-md mx-auto">
          {result.riskSummary}
        </p>
      </div>

      {/* Possible Conditions */}
      {result.conditions?.length > 0 && (
        <div className="mb-6 animate-fade-in-up" style={{ animationDelay: "0.2s", opacity: 0, animationFillMode: "forwards" }}>
          <h3 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)] mb-3">
            Possible Conditions
          </h3>
          <div className="space-y-3">
            {result.conditions.map((cond, idx) => (
              <ConditionCard key={idx} condition={cond} index={idx} />
            ))}
          </div>
        </div>
      )}

      {/* AI Explanation */}
      <div className="p-4 rounded-xl border border-[var(--color-border)] bg-[var(--color-bg-subtle)] mb-6 animate-fade-in-up" style={{ animationDelay: "0.3s", opacity: 0, animationFillMode: "forwards" }}>
        <h3 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)] mb-2">
          AI Explanation
        </h3>
        <p className="text-[13px] leading-relaxed text-[var(--color-text-secondary)]">
          {result.explanation}
        </p>
      </div>

      {/* Care Recommendations + When to See Doctor + Differential Notes */}
      <div className="mb-6 animate-fade-in-up" style={{ animationDelay: "0.4s", opacity: 0, animationFillMode: "forwards" }}>
        <CareSection
          recommendations={result.careRecommendations}
          whenToSeeDoctor={result.whenToSeeDoctor}
          riskLevel={result.riskLevel}
          bodyPart={result.bodyPartDetected || ""}
          duration={result.durationDetected || ""}
          differentialNotes={result.differentialNotes || ""}
        />
      </div>

      {/* Disclaimer */}
      <div className="mb-8 animate-fade-in-up" style={{ animationDelay: "0.5s", opacity: 0, animationFillMode: "forwards" }}>
        <Disclaimer />
      </div>

      {/* Actions */}
      <div className="flex flex-col sm:flex-row items-center justify-center gap-3 animate-fade-in-up" style={{ animationDelay: "0.6s", opacity: 0, animationFillMode: "forwards" }}>
        <Link
          href="/analyze"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-[var(--color-accent)] text-white font-semibold text-sm hover:bg-[var(--color-accent-hover)] transition-all"
        >
          New Analysis
        </Link>
        <button
          onClick={() => generateReport(result)}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl border border-[var(--color-border)] text-[var(--color-text-secondary)] font-medium text-sm hover:border-[var(--color-accent)] hover:text-[var(--color-accent)] transition-all"
        >
          📄 Download PDF Report
        </button>
      </div>
    </div>
  );
}
