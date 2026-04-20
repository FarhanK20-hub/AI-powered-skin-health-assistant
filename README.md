# 🩺 DermSight AI

> **AI-powered skin health assistant** — Upload a photo or describe your symptoms, and get an instant preliminary assessment with care recommendations.

**⚠️ DermSight AI is NOT a medical diagnosis tool.** Results are AI-generated estimations and should never be treated as definitive medical advice. Always consult a qualified dermatologist or healthcare professional for proper diagnosis and treatment.

---

## 📌 What is DermSight AI?

DermSight AI is a web application that uses **artificial intelligence** to analyze skin images and symptom descriptions. Think of it as a smart assistant that can look at a photo of your skin and tell you:

- **What it might be** — The AI identifies possible conditions from a database of 50+ skin conditions
- **How concerned you should be** — A risk score (Low / Medium / High) based on the analysis
- **What to do next** — Tailored care recommendations and guidance on when to see a doctor

### How is this different from Googling symptoms?

Unlike a web search, DermSight AI uses a **trained neural network** (a type of AI that learns from thousands of real medical images) to analyze your actual photo. It also understands the context of your symptoms — where on your body it is, how long you've had it, and what it looks and feels like — to give you a more personalized assessment.

### What it CAN do:
- ✅ Identify patterns similar to 50+ known skin conditions
- ✅ Provide a risk assessment (Low / Medium / High)
- ✅ Give safe, non-prescription care recommendations
- ✅ Tell you when you should see a dermatologist
- ✅ Generate a PDF report to bring to your doctor
- ✅ Work completely offline (no data sent to external servers)

### What it CANNOT do:
- ❌ Provide a medical diagnosis
- ❌ Replace a dermatologist visit
- ❌ Prescribe medication or treatment
- ❌ Detect every possible skin condition
- ❌ Analyze non-skin images (it will politely ask you to upload a skin photo instead)

---

## 🔬 How Does the AI Work?

DermSight AI uses a **4-step pipeline** to analyze your input:

### Step 1 — Image Analysis (Neural Network)

When you upload a photo, it goes through a **Convolutional Neural Network (CNN)** — a type of AI specifically designed to understand images.

```
Your Photo → Resize to 224×224 → MobileNetV2 Neural Network → 7 Skin Condition Probabilities
```

- **Architecture**: MobileNetV2 (a lightweight neural network by Google, designed to run fast even on CPUs)
- **Training**: Pretrained on ImageNet (14 million general images), then fine-tuned on HAM10000 (10,015 dermatoscopic images of skin lesions)
- **Output**: Probability scores for 7 skin conditions

Before analysis, the system validates your image using:
- **HSV skin detection** — Checks if the image contains skin-colored pixels (works for all skin tones, Fitzpatrick Types I–VI)
- **Texture analysis** — Uses Laplacian edge detection to distinguish real photos from screenshots, text, or flat graphics
- If the image doesn't look like skin, you'll get a helpful message explaining what kind of photo to upload

### Step 2 — Symptom Processing (NLP)

Your text description is analyzed using **Natural Language Processing** — the AI looks for medically relevant keywords and phrases.

```
"itchy red rash on my arm for 2 weeks" → Keywords: [itch, red, rash] + Body part: arm + Duration: 2 weeks
```

The system extracts:
- **Symptoms** — Matched against a database of 100+ medical keywords
- **Body location** — Where on your body (face, arms, scalp, etc.) — used as "anatomical priors" since certain conditions favor certain body parts
- **Duration** — How long you've had it (just noticed → years) — helps distinguish acute vs. chronic conditions
- **Severity** — How bad it is (mild, moderate, severe) — adjusts the risk score

### Step 3 — Multimodal Fusion

When you provide BOTH an image and symptoms, the system combines them:

```
Final Score = (Image Score × 70%) + (Symptom Score × 30%)
```

The 70/30 weighting reflects that image analysis is generally more reliable than symptom keywords, but symptoms provide valuable context that images alone can't capture.

### Step 4 — Risk Classification & Care Output

The combined score maps to three risk levels:

| Score Range | Risk Level | What It Means |
|------------|-----------|--------------|
| 0 – 34% | 🟢 **Low** | Likely benign — monitor for changes |
| 35 – 64% | 🟡 **Medium** | Worth a dermatologist check in 2–4 weeks |
| 65 – 100% | 🔴 **High** | See a dermatologist as soon as possible |

The system intentionally errs on the side of caution — it will flag a condition for professional review rather than dismiss it.

---

## 🖥️ Features

| Feature | Description |
|---------|-------------|
| **Image Analysis** | Upload a skin photo — the CNN identifies visual patterns |
| **Symptom Processing** | Describe symptoms or use quick-add chips |
| **Body-Part Awareness** | Select where on your body — adjusts condition probabilities |
| **Duration Tracking** | Tell us how long — distinguishes acute vs. chronic |
| **50+ Conditions** | Detects conditions across 7 categories |
| **Risk Gauge** | Visual semicircle gauge with animated score |
| **Condition Cards** | Top matches with confidence percentages and descriptions |
| **Differential Reasoning** | Explains why certain conditions are more/less likely |
| **Condition-Specific Care** | Tailored advice per condition, not just generic tips |
| **Irrelevant Image Detection** | Rejects non-skin images with helpful photo tips |
| **Dark Mode** | Toggle between light and dark themes |
| **PDF Reports** | Download results as a printable document for your doctor |
| **Session History** | Track multiple analyses during your browser session |
| **Privacy-First** | Images processed locally, never stored |

---

## 🧰 Tech Stack

| Component | Technology | Why |
|-----------|-----------|-----|
| **Frontend** | Next.js, Tailwind CSS, React | Modern, fast, component-based UI |
| **Backend** | FastAPI (Python) | High-performance async API framework |
| **ML Model** | MobileNetV2 (PyTorch) | Lightweight CNN, fast even on CPU |
| **Training Data** | HAM10000 via DermaMNIST | Industry-standard dermatology dataset |
| **NLP** | Custom keyword extractor | Body-part priors, duration parsing, severity detection |
| **Image Validation** | HSV analysis + Laplacian filter | Skin detection across all skin tones |

---

## 🚀 Getting Started (Complete Guide)

### Prerequisites — What You Need to Install First

Before you can run DermSight AI, you need two things installed on your computer:

#### 1. Python (version 3.10 or higher)

Python is the programming language the backend is written in.

- **Download**: https://www.python.org/downloads/
- **During installation**: ✅ Check the box that says **"Add Python to PATH"** — this is very important!
- **Verify**: Open a terminal/command prompt and type:
  ```bash
  python --version
  ```
  You should see something like `Python 3.12.0`

#### 2. Node.js (version 18 or higher)

Node.js runs the frontend web application.

- **Download**: https://nodejs.org/ (choose the **LTS** version)
- **Verify**: Open a terminal and type:
  ```bash
  node --version
  npm --version
  ```
  You should see version numbers for both.

---

### Step 1 — Download the Project

If you have Git installed:
```bash
git clone <your-repo-url>
cd dermsight-ai-tool
```

Or download the ZIP from GitHub and extract it.

---

### Step 2 — Set Up the Backend (AI Server)

Open a terminal and navigate to the `backend` folder:

```bash
cd backend
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

> 💡 **What this installs**: FastAPI (web framework), PyTorch (AI framework), Pillow (image processing), NumPy (math), and a few other libraries. This may take a few minutes on the first run.

Start the backend server:

```bash
python -m uvicorn main:app --reload --port 8000
```

You should see output like:
```
[DermSight] Loading model from ml/models/dermsight_model.pth...
[DermSight] Model loaded (mobilenet_v2, val_acc=XX.X%)
INFO:     Uvicorn running on http://127.0.0.1:8000
```

> ✅ **Keep this terminal open** — the backend needs to stay running.

---

### Step 3 — Set Up the Frontend (Web Interface)

Open a **new terminal** (don't close the backend one!) and navigate to the `frontend` folder:

```bash
cd frontend
```

Install JavaScript packages:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

You should see:
```
▲ Next.js 16.x.x
- Local: http://localhost:3000
```

---

### Step 4 — Open the App

Open your web browser and go to: **http://localhost:3000**

You should see the DermSight AI landing page. Click **"Start Analysis"** to begin!

---

### Step 5 — Train Your Own Model (Optional)

A pre-trained model is already included (`backend/ml/models/dermsight_model.pth`). But if you want to train it yourself:

```bash
cd backend
pip install medmnist    # Install the dataset library
python ml/train.py      # Takes ~5-10 minutes on CPU
```

This will:
1. Download the DermaMNIST dataset (a subset of HAM10000)
2. Train a MobileNetV2 model for 3 epochs
3. Save the best model to `ml/models/dermsight_model.pth`

---

## 📁 Project Structure

```
dermsight-ai-tool/
│
├── backend/                          # Python AI Server
│   ├── main.py                       # FastAPI app entry point — starts the server
│   ├── config.py                     # Configuration (CORS, model path, disclaimer text)
│   ├── schemas.py                    # Pydantic models — defines the API response structure
│   ├── routers/
│   │   └── analyze.py                # POST /api/analyze endpoint — receives image + symptoms
│   ├── ml/
│   │   ├── inference.py              # 🧠 THE BRAIN — CNN inference, NLP, fusion, all AI logic
│   │   ├── train.py                  # Training script (uses DermaMNIST / HAM10000)
│   │   └── models/
│   │       └── dermsight_model.pth   # Pre-trained MobileNetV2 weights (~16MB)
│   └── requirements.txt              # Python dependencies list
│
├── frontend/                         # Next.js Web Application
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.js               # Landing page — hero section, how-it-works, CTA
│   │   │   ├── layout.js             # Root layout — navbar, footer, dark mode init
│   │   │   ├── globals.css           # Design system — colors, animations, dark mode
│   │   │   ├── analyze/
│   │   │   │   └── page.js           # Analysis input page — image upload + symptom form
│   │   │   ├── results/
│   │   │   │   └── page.js           # Results display — risk gauge, conditions, care
│   │   │   └── about/
│   │   │       └── page.js           # About page — how AI works, all conditions, safety
│   │   ├── components/
│   │   │   ├── Navbar.js             # Top navigation with dark mode toggle
│   │   │   ├── Footer.js             # Page footer with links
│   │   │   ├── ImageUpload.js        # Drag-and-drop image upload with preview
│   │   │   ├── SymptomInput.js       # Symptom text + categorized chips + body part + duration
│   │   │   ├── RiskGauge.js          # Animated SVG semicircle risk gauge
│   │   │   ├── ConditionCard.js      # Individual condition result card
│   │   │   ├── CareSection.js        # Care recommendations + when-to-see-doctor + differential
│   │   │   ├── Disclaimer.js         # Safety disclaimer banner
│   │   │   ├── TrustBadges.js        # Trust indicators on landing page
│   │   │   └── SkeletonLoader.js     # Loading skeleton for results page
│   │   ├── services/
│   │   │   └── api.js                # API client — sends requests to backend
│   │   └── utils/
│   │       ├── history.js            # Session history management
│   │       └── pdf.js                # PDF report generation
│   ├── package.json                  # JavaScript dependencies
│   └── tailwind.config.js            # Tailwind CSS configuration
│
└── README.md                         # This file
```

---

## 🧪 Conditions Detected

DermSight AI can identify **50+ skin conditions** across 7 categories:

### 🖼️ Via Image (CNN — 7 classes trained on HAM10000)
| Condition | Risk |
|-----------|------|
| Actinic keratoses | 🟡 Medium |
| Basal cell carcinoma | 🔴 High |
| Benign keratosis | 🟢 Low |
| Dermatofibroma | 🟢 Low |
| Melanoma | 🔴 High |
| Melanocytic nevi (moles) | 🟢 Low |
| Vascular lesions | 🟡 Medium |

### 📝 Via Symptoms (NLP — 45+ additional conditions)

**Inflammatory**: Eczema, Psoriasis, Rosacea, Seborrheic dermatitis, Lichen planus, Perioral dermatitis, Pityriasis rosea, Lupus rash, Dermatomyositis

**Infections**: Cellulitis, Impetigo, MRSA, Shingles, Cold sores, Warts, Molluscum, Ringworm, Athlete's foot, Jock itch, Nail fungus, Scabies, Oral thrush

**Acne & Follicular**: Acne vulgaris, Cystic acne, Folliculitis, Boils, Hidradenitis suppurativa

**Allergic**: Contact dermatitis, Hives, Angioedema, Drug eruption, Bug bites, Tick bites, Sunburn

**Pigment & Growth**: Vitiligo, Melasma, Post-inflammatory hyperpigmentation, Skin tags, Lipoma, Keloid, Sebaceous cyst

**Hair & Scalp**: Alopecia areata, Scalp psoriasis, Cradle cap

**Pediatric**: Diaper rash, Heat rash, Hand-foot-mouth disease

---

## 🛡️ Safety Design Principles

DermSight AI was designed with safety as the #1 priority:

1. **Never diagnoses** — Results are always framed as "possible matches," never "diagnoses"
2. **No prescriptions** — Only safe, non-medicated care advice is given
3. **Conservative bias** — The system flags conditions for review rather than dismissing them
4. **Always disclaims** — Every single response includes a medical disclaimer
5. **Doctor guidance** — Every result includes context-appropriate "When to See a Doctor" advice
6. **Privacy-first** — Images are processed in memory and never stored anywhere
7. **Irrelevant rejection** — Non-skin images are rejected with helpful photo tips
8. **Transparent** — The About page explains exactly how the AI works

---

## ❓ FAQ

### "Is this accurate?"
The CNN model achieves ~77% accuracy on the HAM10000 test set for 7 lesion types. Symptom analysis uses curated medical keyword matching. This is a preliminary screening tool, not a replacement for a dermatologist.

### "Does it work on dark skin?"
Yes. The image validation system uses HSV-based skin detection calibrated across all Fitzpatrick skin types (I through VI), from very fair to very dark skin.

### "Is my data stored anywhere?"
No. Images are processed in your computer's memory (RAM) during analysis and are never written to disk or sent to any external server. Everything runs locally.

### "What if I upload a non-skin image?"
The system will detect it's not a skin image and politely tell you to upload a photo of the affected area instead. It uses skin color detection and texture analysis to identify irrelevant images.

### "Can I use this on my phone?"
Yes — the web interface is responsive and works on mobile browsers. Just open `http://localhost:3000` (or your deployed URL) on your phone's browser.

### "Do I need an internet connection?"
Only for the initial setup (downloading packages). Once set up, DermSight AI runs entirely offline on your computer.

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| `python: command not found` | Install Python and make sure "Add Python to PATH" was checked during installation |
| `npm: command not found` | Install Node.js from https://nodejs.org |
| `ModuleNotFoundError: No module named 'torch'` | Run `pip install -r requirements.txt` in the `backend` folder |
| `Model not found` error | Run `python ml/train.py` from the `backend` folder to train the model, or ensure `dermsight_model.pth` exists in `backend/ml/models/` |
| `CORS error` in browser console | Make sure the backend is running on port 8000 and frontend on port 3000 |
| Frontend shows "Analysis failed" | Check that the backend terminal is running and shows no errors |
| `EACCES permission denied` on npm | Try `npm install --legacy-peer-deps` or run terminal as administrator |
| Images always rejected | Ensure you're uploading a real photo (not a screenshot) of skin with good lighting |

---

## 📄 Architecture Diagram

```
┌─────────────────────────┐        ┌──────────────────────────────────────┐
│   Frontend (Next.js)    │        │         Backend (FastAPI)            │
│   http://localhost:3000  │        │   http://localhost:8000              │
│                         │        │                                      │
│  ┌───────────────────┐  │  POST  │  ┌──────────────────────────────┐   │
│  │  Analyze Page     │──┼────────┼──│  /api/analyze                │   │
│  │  - Image Upload   │  │        │  │  (multipart form)            │   │
│  │  - Symptom Input  │  │        │  └──────────┬───────────────────┘   │
│  │  - Body Part      │  │        │             │                       │
│  │  - Duration       │  │        │     ┌───────▼───────┐               │
│  └───────────────────┘  │        │     │  Image bytes  │               │
│                         │        │     │  + symptom    │               │
│  ┌───────────────────┐  │        │     │    text       │               │
│  │  Results Page     │◀─┼────────┼─┐  └───────┬───────┘               │
│  │  - Risk Gauge     │  │  JSON  │ │          │                       │
│  │  - Conditions     │  │        │ │  ┌───────▼───────────────────┐   │
│  │  - Care Tips      │  │        │ │  │   inference.py            │   │
│  │  - Differential   │  │        │ │  │                           │   │
│  │  - PDF Download   │  │        │ │  │  1. Validate image        │   │
│  └───────────────────┘  │        │ │  │     (HSV + texture)       │   │
│                         │        │ │  │  2. CNN prediction        │   │
└─────────────────────────┘        │ │  │     (MobileNetV2)         │   │
                                   │ │  │  3. Symptom NLP           │   │
                                   │ │  │     (keyword + body part  │   │
                                   │ │  │      + duration + severity)│  │
                                   │ │  │  4. Fusion (70/30)        │   │
                                   │ │  │  5. Risk classification   │   │
                                   │ │  │  6. Care recommendations  │   │
                                   │ │  │  7. Explanation builder   │   │
                                   │ └──│                           │   │
                                   │    └───────────────────────────┘   │
                                   └──────────────────────────────────────┘
```

---

## 📝 API Reference

### `POST /api/analyze`

Analyze a skin image and/or symptom description.

**Request** (multipart/form-data):
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `image` | File | No | Skin photo (JPEG, PNG, HEIC — max 10MB) |
| `symptoms` | String | No | Text description of symptoms |

> At least one of `image` or `symptoms` must be provided.

**Response** (JSON):
```json
{
  "riskLevel": "Medium",
  "riskScore": 45,
  "riskSummary": "Moderate concern — consider scheduling a dermatologist visit within 2–4 weeks.",
  "conditions": [
    {
      "name": "Eczema (Atopic dermatitis)",
      "confidence": 72.3,
      "icon": "🟣",
      "description": "A chronic inflammatory skin condition..."
    }
  ],
  "explanation": "Based on your reported symptoms (itch, red, rash)...",
  "careRecommendations": [
    { "text": "Moisturize frequently...", "type": "do" },
    { "text": "Avoid harsh soaps...", "type": "avoid" }
  ],
  "whenToSeeDoctor": "We recommend scheduling an appointment...",
  "disclaimer": "DermSight AI is an AI-powered...",
  "analysisMode": "symptoms",
  "bodyPartDetected": "arms",
  "durationDetected": "1-3 weeks",
  "differentialNotes": "The primary consideration is Eczema..."
}
```

### `GET /api/health`

Check if the API and model are operational.

### `GET /`

Returns basic API info.

---

## 📜 License

MIT — Free for personal and educational use.

---

**Built with ❤️ for accessible skin health awareness.**

*Remember: When in doubt, see a dermatologist. No AI can replace the trained eye and clinical judgment of a medical professional.*
