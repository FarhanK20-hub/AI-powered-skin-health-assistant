"use client";

import { useEffect, useState } from "react";

export default function RiskGauge({ riskLevel, riskScore }) {
  const [animatedScore, setAnimatedScore] = useState(0);

  useEffect(() => {
    // Animate the score from 0 to target
    const timer = setTimeout(() => setAnimatedScore(riskScore), 100);
    return () => clearTimeout(timer);
  }, [riskScore]);

  const colors = {
    Low: { stroke: "var(--color-success)", bg: "var(--color-success-soft)", text: "var(--color-success)" },
    Medium: { stroke: "var(--color-warning)", bg: "var(--color-warning-soft)", text: "var(--color-warning)" },
    High: { stroke: "var(--color-danger)", bg: "var(--color-danger-soft)", text: "var(--color-danger)" },
  };

  const c = colors[riskLevel] || colors.Medium;

  // SVG semicircle gauge
  const radius = 90;
  const circumference = Math.PI * radius;
  const offset = circumference - (animatedScore / 100) * circumference;

  return (
    <div className="flex flex-col items-center">
      <div className="relative w-52 h-28 mb-2">
        <svg viewBox="0 0 200 110" className="w-full h-full">
          {/* Background arc */}
          <path
            d="M 10 100 A 90 90 0 0 1 190 100"
            fill="none"
            stroke="var(--color-border)"
            strokeWidth="12"
            strokeLinecap="round"
          />
          {/* Colored arc */}
          <path
            d="M 10 100 A 90 90 0 0 1 190 100"
            fill="none"
            stroke={c.stroke}
            strokeWidth="12"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            className="transition-all duration-1000 ease-out"
          />
        </svg>

        {/* Center text */}
        <div className="absolute inset-0 flex flex-col items-center justify-end pb-0">
          <span
            className="text-3xl font-bold transition-colors"
            style={{ color: c.text }}
          >
            {animatedScore}%
          </span>
        </div>
      </div>

      {/* Risk label */}
      <div
        className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full text-sm font-semibold"
        style={{ backgroundColor: c.bg, color: c.text }}
      >
        <span className="w-2 h-2 rounded-full" style={{ backgroundColor: c.text }} />
        {riskLevel} Risk
      </div>
    </div>
  );
}
