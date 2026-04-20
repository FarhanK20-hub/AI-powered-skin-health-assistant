"""
DermSight AI — Pydantic Schemas
"""

from pydantic import BaseModel
from typing import Optional


class ConditionResult(BaseModel):
    name: str
    confidence: float
    icon: str
    description: str


class CareRecommendation(BaseModel):
    text: str
    type: str  # "do" | "avoid" | "monitor"


class AnalyzeResponse(BaseModel):
    riskLevel: str          # "Low" | "Medium" | "High"
    riskScore: int          # 0-100
    riskSummary: str        # One-line guidance
    conditions: list[ConditionResult]
    explanation: str        # Multi-paragraph dermatologist-quality explanation
    careRecommendations: list[CareRecommendation]
    whenToSeeDoctor: str    # Guidance text
    disclaimer: str         # Always present
    analysisMode: str       # "image" | "symptoms" | "combined" | "rejected"
    imageRejected: Optional[bool] = False
    rejectionReason: Optional[str] = ""
    bodyPartDetected: Optional[str] = ""       # Detected body area from symptoms
    durationDetected: Optional[str] = ""       # How long the condition has been present
    differentialNotes: Optional[str] = ""      # Dermatologist-style differential reasoning


class HealthCheckResponse(BaseModel):
    status: str
    modelLoaded: bool
    version: str
