"""
DermSight AI — Analysis Router
Handles skin image + symptom analysis with the local ML model.
"""

from fastapi import APIRouter, UploadFile, File, Form
from typing import Optional
from schemas import AnalyzeResponse
from ml.inference import local_analyzer

router = APIRouter(prefix="/api", tags=["Analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_skin(
    image: Optional[UploadFile] = File(None),
    symptoms: Optional[str] = Form(""),
):
    """
    Analyze a skin image and/or symptom description.

    Accepts multipart/form-data with:
    - image: Optional skin photo (JPEG/PNG)
    - symptoms: Optional text description of symptoms

    Returns risk assessment, possible conditions, care recommendations,
    and safety disclaimers.
    """
    # Read image bytes if provided
    image_bytes = None
    if image and image.filename:
        image_bytes = await image.read()

    # Run prediction through the local model
    result = local_analyzer.predict(
        image_bytes=image_bytes,
        symptom_desc=symptoms or "",
    )

    return result


@router.get("/health")
def health_check():
    """Check if the API and model are operational."""
    return {
        "status": "healthy",
        "modelLoaded": local_analyzer.loaded,
        "version": "2.0.0",
    }
