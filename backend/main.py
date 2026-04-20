"""
DermSight AI — Backend Server
==============================
Production-grade FastAPI server for AI-powered skin health analysis.
Uses a locally trained EfficientNet/MobileNet model.
No authentication required — open access.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import CORS_ORIGINS
from routers.analyze import router as analyze_router

app = FastAPI(
    title="DermSight AI",
    description="AI-powered skin health assistant — not a medical diagnosis tool",
    version="2.0.0",
)

# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────────────────────────────────────
app.include_router(analyze_router)


@app.get("/")
def root():
    return {
        "name": "DermSight AI",
        "version": "2.0.0",
        "description": "AI-powered skin health assistant",
        "disclaimer": "Not a medical diagnosis tool. Always consult a dermatologist.",
    }