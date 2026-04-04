import torch
from fastapi import APIRouter
from app.schemas.response import HealthResponse
from app.api.upload import yolo_detector

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="healthy",
        model_loaded=yolo_detector is not None and yolo_detector.model is not None,
        gpu_available=torch.cuda.is_available(),
        device="cuda" if torch.cuda.is_available() else "cpu"
    )
