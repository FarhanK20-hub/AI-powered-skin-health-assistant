import Disclaimer from "@/components/Disclaimer";
import Link from "next/link";

const CONDITION_CATEGORIES = {
  "CNN Image Detection (7 classes)": [
    { name: "Actinic keratoses", risk: "Medium", icon: "⚠️" },
    { name: "Basal cell carcinoma", risk: "High", icon: "🔴" },
    { name: "Benign keratosis", risk: "Low", icon: "🟢" },
    { name: "Dermatofibroma", risk: "Low", icon: "🟢" },
    { name: "Melanoma", risk: "High", icon: "🔴" },
    { name: "Melanocytic nevi (moles)", risk: "Low", icon: "🟡" },
    { name: "Vascular lesions", risk: "Medium", icon: "🟠" },
  ],
  "Inflammatory & Autoimmune": [
    { name: "Eczema / Atopic dermatitis", risk: "Medium", icon: "🟣" },
    { name: "Psoriasis", risk: "Medium", icon: "🔷" },
    { name: "Rosacea", risk: "Low", icon: "🔴" },
    { name: "Seborrheic dermatitis", risk: "Low", icon: "🟡" },
    { name: "Lichen planus", risk: "Medium", icon: "🟣" },
    { name: "Perioral dermatitis", risk: "Low", icon: "🟡" },
    { name: "Pityriasis rosea", risk: "Low", icon: "🟡" },
    { name: "Lupus skin rash", risk: "High", icon: "🔴" },
    { name: "Dermatomyositis", risk: "High", icon: "🔴" },
  ],
  "Infections (Bacterial, Viral, Fungal)": [
    { name: "Cellulitis", risk: "High", icon: "🔴" },
    { name: "Impetigo", risk: "Medium", icon: "🟠" },
    { name: "MRSA skin infection", risk: "High", icon: "🔴" },
    { name: "Shingles (Herpes zoster)", risk: "High", icon: "🔴" },
    { name: "Cold sore (Herpes simplex)", risk: "Low", icon: "🟠" },
    { name: "Warts", risk: "Low", icon: "🟢" },
    { name: "Molluscum contagiosum", risk: "Low", icon: "🟡" },
    { name: "Ringworm / Tinea", risk: "Low", icon: "🟤" },
    { name: "Athlete's foot", risk: "Low", icon: "🟤" },
    { name: "Jock itch", risk: "Low", icon: "🟤" },
    { name: "Nail fungus", risk: "Low", icon: "🟤" },
    { name: "Scabies", risk: "Medium", icon: "🟠" },
  ],
  "Acne & Follicular": [
    { name: "Acne vulgaris", risk: "Low", icon: "🔵" },
    { name: "Cystic acne", risk: "Medium", icon: "🔵" },
    { name: "Folliculitis", risk: "Low", icon: "🟡" },
    { name: "Boil (Furuncle)", risk: "Medium", icon: "🟠" },
    { name: "Hidradenitis suppurativa", risk: "High", icon: "🔴" },
  ],
  "Allergic & Reactive": [
    { name: "Contact dermatitis", risk: "Low", icon: "🟡" },
    { name: "Hives (Urticaria)", risk: "Medium", icon: "🟠" },
    { name: "Angioedema", risk: "High", icon: "🔴" },
    { name: "Drug eruption", risk: "High", icon: "🔴" },
    { name: "Bug bite reaction", risk: "Low", icon: "🟡" },
    { name: "Sunburn", risk: "Low", icon: "🟠" },
  ],
  "Pigment & Growth": [
    { name: "Vitiligo", risk: "Low", icon: "⬜" },
    { name: "Melasma", risk: "Low", icon: "🟤" },
    { name: "Post-inflammatory hyperpigmentation", risk: "Low", icon: "🟤" },
    { name: "Skin tag", risk: "Low", icon: "🟢" },
    { name: "Lipoma", risk: "Low", icon: "🟢" },
    { name: "Keloid", risk: "Low", icon: "🟡" },
    { name: "Sebaceous cyst", risk: "Low", icon: "🟢" },
  ],
};

export default function AboutPage() {
  const totalConditions = Object.values(CONDITION_CATEGORIES).flat().length;

  return (
    <div className="max-w-3xl mx-auto px-5 py-12">
      {/* Header */}
      <div className="mb-10 animate-fade-in-up" style={{ opacity: 0, animationFillMode: "forwards" }}>
        <p className="text-[12px] font-semibold uppercase tracking-widest text-[var(--color-accent)] mb-2">
          About
        </p>
        <h1 className="text-2xl sm:text-3xl font-bold text-[var(--color-text)] mb-3">
          How DermSight AI works
        </h1>
        <p className="text-sm text-[var(--color-text-secondary)] max-w-lg leading-relaxed">
          A transparent look at the technology behind our dermatologist-grade AI skin health assistant,
          capable of analyzing {totalConditions}+ skin conditions.
        </p>
      </div>

      {/* AI Pipeline */}
      <div className="space-y-6 mb-12">
        {[
          {
            step: "1",
            title: "Image Analysis",
            icon: "🖼️",
            desc: "When you upload a photo, it's processed by a convolutional neural network (CNN) based on the MobileNetV2 architecture. The model was trained on the HAM10000 dataset — over 10,000 dermatoscopic images across 7 skin lesion categories. The system also validates images using HSV-based skin detection (supporting all skin tones, Fitzpatrick Types I–VI) and texture analysis to reject irrelevant uploads.",
            tech: "Transfer learning · MobileNetV2 · PyTorch · HSV skin detection · Laplacian texture analysis",
          },
          {
            step: "2",
            title: "Symptom Processing",
            icon: "📝",
            desc: "Your text description is analyzed using NLP-based keyword extraction with stem matching. The system identifies medically relevant terms and maps them to a curated database of 50+ conditions. It also detects body-part mentions (using anatomical priors), duration/timeline references, and severity modifiers to build a comprehensive clinical picture.",
            tech: "Keyword NLP · Body-part priors · Duration parsing · Severity detection · 50+ condition database",
          },
          {
            step: "3",
            title: "Multimodal Fusion",
            icon: "🔗",
            desc: "When both image and text inputs are provided, the system uses weighted fusion — 70% weight on image predictions and 30% on symptom analysis — to produce a combined risk score. Body-part context adjusts condition probabilities (e.g., psoriasis is more likely on elbows/knees), and duration helps distinguish acute reactions from chronic conditions.",
            tech: "Weighted fusion · Anatomical priors · Temporal context · Confidence calibration",
          },
          {
            step: "4",
            title: "Dermatologist-Grade Output",
            icon: "🩺",
            desc: "The system generates a comprehensive assessment including: risk classification (Low < 35% < Medium < 65% < High), top condition matches with confidence scores, condition-specific care recommendations (not just generic advice), differential reasoning explaining why certain conditions are more/less likely, and clear guidance on when to see a doctor.",
            tech: "Risk classification · Condition-specific care · Differential reasoning · Safety bias",
          },
        ].map((item, idx) => (
          <div
            key={idx}
            className="flex gap-5 p-5 rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg-subtle)] hover:border-[var(--color-accent)]/20 transition-all animate-fade-in-up"
            style={{ animationDelay: `${idx * 0.1}s`, opacity: 0, animationFillMode: "forwards" }}
          >
            <div className="flex-shrink-0 w-10 h-10 rounded-xl bg-[var(--color-accent-soft)] flex items-center justify-center text-lg">
              {item.icon}
            </div>
            <div>
              <div className="flex items-center gap-2 mb-1">
                <span className="text-[11px] font-bold text-[var(--color-accent)]">STEP {item.step}</span>
              </div>
              <h3 className="text-[15px] font-semibold text-[var(--color-text)] mb-2">{item.title}</h3>
              <p className="text-[13px] text-[var(--color-text-secondary)] leading-relaxed mb-2">{item.desc}</p>
              <p className="text-[11px] text-[var(--color-text-muted)] font-medium">{item.tech}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Model Details */}
      <div className="p-5 rounded-2xl border border-[var(--color-border)] bg-[var(--color-bg-subtle)] mb-8">
        <h3 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)] mb-4">
          Model Details
        </h3>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
          {[
            { label: "Architecture", value: "MobileNetV2" },
            { label: "Training Data", value: "HAM10000 / DermaMNIST" },
            { label: "Image Classes", value: "7 skin conditions" },
            { label: "Symptom Conditions", value: `${totalConditions}+ total` },
            { label: "Transfer Learning", value: "ImageNet pretrained" },
            { label: "Framework", value: "PyTorch" },
          ].map((item, idx) => (
            <div key={idx}>
              <p className="text-[11px] font-medium text-[var(--color-text-muted)] uppercase tracking-wider">{item.label}</p>
              <p className="text-[13px] font-semibold text-[var(--color-text)] mt-0.5">{item.value}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Conditions by Category */}
      <div className="mb-8">
        <h3 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)] mb-4">
          All Detectable Conditions ({totalConditions})
        </h3>
        <div className="space-y-4">
          {Object.entries(CONDITION_CATEGORIES).map(([category, conditions], catIdx) => (
            <div key={catIdx} className="p-4 rounded-xl border border-[var(--color-border)] bg-[var(--color-bg-subtle)]">
              <h4 className="text-[12px] font-semibold text-[var(--color-text)] mb-3 flex items-center gap-2">
                {category}
                <span className="text-[10px] font-normal text-[var(--color-text-muted)] px-2 py-0.5 rounded-full bg-[var(--color-bg)]">
                  {conditions.length}
                </span>
              </h4>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
                {conditions.map((item, idx) => (
                  <div key={idx} className="flex items-center gap-2.5 py-1.5 px-2 rounded-lg hover:bg-[var(--color-bg)] transition-colors">
                    <span className="text-sm">{item.icon}</span>
                    <span className="text-[12px] text-[var(--color-text)] flex-1">{item.name}</span>
                    <span className={`text-[10px] font-medium px-2 py-0.5 rounded-full ${
                      item.risk === "High"
                        ? "bg-[var(--color-danger-soft)] text-[var(--color-danger)]"
                        : item.risk === "Medium"
                        ? "bg-[var(--color-warning-soft)] text-[var(--color-warning)]"
                        : "bg-[var(--color-success-soft)] text-[var(--color-success)]"
                    }`}>
                      {item.risk}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Safety */}
      <div className="mb-8">
        <h3 className="text-[12px] font-semibold uppercase tracking-wider text-[var(--color-text-muted)] mb-4">
          Safety & Limitations
        </h3>
        <div className="space-y-3">
          {[
            "This tool provides preliminary AI-generated insights only — never medical diagnoses.",
            "Image analysis uses a CNN trained on ~10,000 images covering 7 lesion categories.",
            "Symptom analysis uses NLP keyword matching against a curated medical database.",
            "The system is intentionally conservative — it flags conditions for review rather than dismissing them.",
            "No prescriptions or medication recommendations are ever provided.",
            "Irrelevant images are detected and rejected with helpful guidance.",
            "Your images are processed in memory and are never stored permanently.",
            "We strongly recommend consulting a board-certified dermatologist for any skin concerns.",
          ].map((text, idx) => (
            <div key={idx} className="flex items-start gap-3 text-[13px] text-[var(--color-text-secondary)]">
              <span className="text-[var(--color-accent)] mt-1 flex-shrink-0">•</span>
              {text}
            </div>
          ))}
        </div>
      </div>

      {/* Disclaimer */}
      <Disclaimer />

      {/* CTA */}
      <div className="text-center mt-10">
        <Link
          href="/analyze"
          className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-[var(--color-accent)] text-white font-semibold text-sm hover:bg-[var(--color-accent-hover)] transition-all"
        >
          Try DermSight AI →
        </Link>
      </div>
    </div>
  );
}
