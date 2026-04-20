"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import ImageUpload from "@/components/ImageUpload";
import SymptomInput from "@/components/SymptomInput";
import Disclaimer from "@/components/Disclaimer";
import { analyzeSkin } from "@/services/api";
import { saveToHistory } from "@/utils/history";

export default function AnalyzePage() {
  const router = useRouter();
  const [image, setImage] = useState(null);
  const [symptoms, setSymptoms] = useState("");
  const [chips, setChips] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const loadingMessages = [
    "Processing your input...",
    "Analyzing visual patterns...",
    "Running AI model inference...",
    "Generating assessment...",
  ];
  const [loadingMsg, setLoadingMsg] = useState(loadingMessages[0]);

  async function handleAnalyze() {
    if (!image && !symptoms && chips.length === 0) {
      setError("Please upload an image or describe your symptoms to begin analysis.");
      return;
    }

    setError("");
    setLoading(true);

    // Cycle through loading messages
    let msgIdx = 0;
    const msgInterval = setInterval(() => {
      msgIdx = (msgIdx + 1) % loadingMessages.length;
      setLoadingMsg(loadingMessages[msgIdx]);
    }, 1800);

    try {
      // Combine typed symptoms with selected chips
      const fullSymptoms = [symptoms, ...chips].filter(Boolean).join(", ");
      const result = await analyzeSkin({ image, symptoms: fullSymptoms });

      // Save to session history
      saveToHistory(result);

      // Store result in sessionStorage for the results page
      sessionStorage.setItem("dermsight-result", JSON.stringify(result));

      // Navigate to results
      router.push("/results");
    } catch (err) {
      setError(err.message || "Analysis failed. Please ensure the backend is running.");
    } finally {
      clearInterval(msgInterval);
      setLoading(false);
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-5 py-12">
      {/* Header */}
      <div className="mb-8 animate-fade-in-up" style={{ opacity: 0, animationFillMode: "forwards" }}>
        <p className="text-[12px] font-semibold uppercase tracking-widest text-[var(--color-accent)] mb-2">
          Step 01 — Input
        </p>
        <h1 className="text-2xl sm:text-3xl font-bold text-[var(--color-text)] mb-2">
          Start your analysis
        </h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Upload a clear photo of the affected area and/or describe your symptoms.
        </p>
      </div>

      {/* Disclaimer */}
      <div className="mb-8 animate-fade-in-up" style={{ animationDelay: "0.1s", opacity: 0, animationFillMode: "forwards" }}>
        <Disclaimer />
      </div>

      {/* Form */}
      <div className="space-y-6 animate-fade-in-up" style={{ animationDelay: "0.2s", opacity: 0, animationFillMode: "forwards" }}>
        {/* Image Upload */}
        <ImageUpload onImageSelect={setImage} />

        {/* Divider */}
        <div className="flex items-center gap-4">
          <div className="flex-1 h-px bg-[var(--color-border)]" />
          <span className="text-[11px] font-medium text-[var(--color-text-muted)] uppercase tracking-wider">
            and / or
          </span>
          <div className="flex-1 h-px bg-[var(--color-border)]" />
        </div>

        {/* Symptom Input */}
        <SymptomInput
          onSymptomsChange={setSymptoms}
          onChipsChange={setChips}
        />

        {/* Error */}
        {error && (
          <div className="p-3 rounded-lg bg-[var(--color-danger-soft)] border border-[var(--color-danger)]/20 text-sm text-[var(--color-danger)] animate-scale-in">
            {error}
          </div>
        )}

        {/* Submit Button */}
        <button
          onClick={handleAnalyze}
          disabled={loading}
          className={`
            w-full py-3.5 rounded-xl font-semibold text-sm transition-all duration-200
            flex items-center justify-center gap-2
            ${loading
              ? "bg-[var(--color-accent)]/70 text-white/80 cursor-not-allowed"
              : "bg-[var(--color-accent)] text-white hover:bg-[var(--color-accent-hover)] hover:shadow-lg hover:shadow-[var(--color-accent)]/20 hover:-translate-y-0.5"
            }
          `}
        >
          {loading ? (
            <>
              <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeDasharray="31.4 31.4" />
              </svg>
              {loadingMsg}
            </>
          ) : (
            <>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
              Analyze with DermSight AI
            </>
          )}
        </button>

        <p className="text-[11px] text-center text-[var(--color-text-muted)]">
          Your images are processed locally and never stored permanently.
        </p>
      </div>
    </div>
  );
}
