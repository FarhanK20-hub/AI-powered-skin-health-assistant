"""
DermSight AI — Configuration
"""

import os

# ── Server ───────────────────────────────────────────────────────────────────
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

# ── Model ────────────────────────────────────────────────────────────────────
MODEL_DIR = os.path.join(os.path.dirname(__file__), "ml", "models")
MODEL_PATH = os.path.join(MODEL_DIR, "dermsight_model.pth")

# ── Safety Disclaimer ────────────────────────────────────────────────────────
DISCLAIMER = (
    "DermSight AI is an AI-powered skin health assistant designed to provide "
    "preliminary insights only. It is NOT a medical diagnosis tool. Results are "
    "AI-generated estimations and should never be treated as definitive medical "
    "advice. Always consult a qualified dermatologist or healthcare professional "
    "for proper diagnosis and treatment."
)
