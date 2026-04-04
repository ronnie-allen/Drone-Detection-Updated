from pydantic import BaseModel


class DetectionStats(BaseModel):
    total_frames: int
    total_detections: int
    threat_frames: int
    non_threat_frames: int
    avg_confidence: float
    avg_threat_prob: float
    threat_percentage: float
    categories: dict[str, int]


class ProcessResponse(BaseModel):
    success: bool
    job_id: str
    output_video: str
    stats: DetectionStats


class ErrorResponse(BaseModel):
    error: str


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool
    gpu_available: bool
    device: str
