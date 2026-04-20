"use client";

import { useState } from "react";

const SYMPTOM_CATEGORIES = {
  "Appearance": [
    "Red/Inflamed", "Scaly/Flaky", "Blistering", "Rough texture",
    "Raised bumps", "Flat patch", "Ring-shaped", "Dark spot",
    "White patch", "Crusty", "Pus-filled", "Pearly/Waxy",
  ],
  "Sensation": [
    "Itching", "Burning", "Pain", "Tingling",
    "Numbness", "Tenderness", "No sensation",
  ],
  "Behavior": [
    "Spreading", "Growing", "Bleeding", "Color change",
    "New mole", "Won't heal", "Comes and goes", "Getting worse",
  ],
};

const BODY_PARTS = [
  "Face", "Scalp", "Neck", "Chest", "Back",
  "Arms", "Hands", "Legs", "Feet", "Groin",
];

const DURATION_OPTIONS = [
  "Just noticed", "Few days", "1-2 weeks",
  "A month", "Several months", "Over a year",
];

export default function SymptomInput({ onSymptomsChange, onChipsChange }) {
  const [activeChips, setActiveChips] = useState([]);
  const [text, setText] = useState("");
  const [selectedBodyPart, setSelectedBodyPart] = useState("");
  const [selectedDuration, setSelectedDuration] = useState("");
  const [expandedCategory, setExpandedCategory] = useState("Appearance");

  function toggleChip(chip) {
    const next = activeChips.includes(chip)
      ? activeChips.filter((c) => c !== chip)
      : [...activeChips, chip];
    setActiveChips(next);
    // Combine chips + body part + duration into the chips array
    const allContext = [...next];
    if (selectedBodyPart) allContext.push(`on ${selectedBodyPart.toLowerCase()}`);
    if (selectedDuration) allContext.push(`duration: ${selectedDuration.toLowerCase()}`);
    onChipsChange(allContext);
  }

  function handleBodyPart(part) {
    const next = selectedBodyPart === part ? "" : part;
    setSelectedBodyPart(next);
    const allContext = [...activeChips];
    if (next) allContext.push(`on ${next.toLowerCase()}`);
    if (selectedDuration) allContext.push(`duration: ${selectedDuration.toLowerCase()}`);
    onChipsChange(allContext);
  }

  function handleDuration(dur) {
    const next = selectedDuration === dur ? "" : dur;
    setSelectedDuration(next);
    const allContext = [...activeChips];
    if (selectedBodyPart) allContext.push(`on ${selectedBodyPart.toLowerCase()}`);
    if (next) allContext.push(`duration: ${next.toLowerCase()}`);
    onChipsChange(allContext);
  }

  function handleTextChange(e) {
    setText(e.target.value);
    onSymptomsChange(e.target.value);
  }

  return (
    <div className="space-y-5">
      {/* Symptom Description */}
      <div>
        <label className="text-[12px] font-medium uppercase tracking-wider text-[var(--color-text-muted)] block mb-2">
          Describe your concern
        </label>
        <textarea
          value={text}
          onChange={handleTextChange}
          rows={3}
          placeholder="Describe what you see and feel — e.g., 'I noticed a rough, scaly patch on my forearm that has been itching for about 2 weeks and seems to be spreading...'"
          className="w-full px-4 py-3 rounded-xl bg-[var(--color-bg-subtle)] border border-[var(--color-border)] text-sm text-[var(--color-text)] placeholder:text-[var(--color-text-muted)] focus:outline-none focus:ring-2 focus:ring-[var(--color-accent)]/30 focus:border-[var(--color-accent)] resize-none transition-all"
        />
        <p className="text-[11px] text-[var(--color-text-muted)] mt-1">
          💡 Tip: Mention the location, duration, and how the condition feels for the most accurate analysis.
        </p>
      </div>

      {/* Quick-add Symptoms by Category */}
      <div>
        <label className="text-[12px] font-medium uppercase tracking-wider text-[var(--color-text-muted)] block mb-2">
          Quick-add symptoms
        </label>

        {/* Category Tabs */}
        <div className="flex gap-1 mb-3 border-b border-[var(--color-border)]">
          {Object.keys(SYMPTOM_CATEGORIES).map((cat) => (
            <button
              key={cat}
              onClick={() => setExpandedCategory(cat)}
              className={`
                text-[11px] font-medium px-3 py-2 rounded-t-lg transition-all
                ${expandedCategory === cat
                  ? "bg-[var(--color-accent-soft)] text-[var(--color-accent)] border-b-2 border-[var(--color-accent)]"
                  : "text-[var(--color-text-muted)] hover:text-[var(--color-text-secondary)]"
                }
              `}
            >
              {cat}
            </button>
          ))}
        </div>

        {/* Chips for Selected Category */}
        <div className="flex flex-wrap gap-2">
          {SYMPTOM_CATEGORIES[expandedCategory]?.map((chip) => (
            <button
              key={chip}
              onClick={() => toggleChip(chip)}
              className={`
                text-xs font-medium px-3 py-1.5 rounded-full border transition-all duration-200
                ${activeChips.includes(chip)
                  ? "bg-[var(--color-accent)] text-white border-[var(--color-accent)]"
                  : "bg-transparent text-[var(--color-text-secondary)] border-[var(--color-border)] hover:border-[var(--color-accent)] hover:text-[var(--color-accent)]"
                }
              `}
            >
              {chip}
            </button>
          ))}
        </div>
      </div>

      {/* Body Part Selector */}
      <div>
        <label className="text-[12px] font-medium uppercase tracking-wider text-[var(--color-text-muted)] block mb-2">
          📍 Where on your body?
        </label>
        <div className="flex flex-wrap gap-2">
          {BODY_PARTS.map((part) => (
            <button
              key={part}
              onClick={() => handleBodyPart(part)}
              className={`
                text-xs font-medium px-3 py-1.5 rounded-full border transition-all duration-200
                ${selectedBodyPart === part
                  ? "bg-[var(--color-accent)] text-white border-[var(--color-accent)]"
                  : "bg-transparent text-[var(--color-text-secondary)] border-[var(--color-border)] hover:border-[var(--color-accent)] hover:text-[var(--color-accent)]"
                }
              `}
            >
              {part}
            </button>
          ))}
        </div>
      </div>

      {/* Duration Selector */}
      <div>
        <label className="text-[12px] font-medium uppercase tracking-wider text-[var(--color-text-muted)] block mb-2">
          ⏱ How long have you had this?
        </label>
        <div className="flex flex-wrap gap-2">
          {DURATION_OPTIONS.map((dur) => (
            <button
              key={dur}
              onClick={() => handleDuration(dur)}
              className={`
                text-xs font-medium px-3 py-1.5 rounded-full border transition-all duration-200
                ${selectedDuration === dur
                  ? "bg-[var(--color-accent)] text-white border-[var(--color-accent)]"
                  : "bg-transparent text-[var(--color-text-secondary)] border-[var(--color-border)] hover:border-[var(--color-accent)] hover:text-[var(--color-accent)]"
                }
              `}
            >
              {dur}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
