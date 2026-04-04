import uuid
import logging
import asyncio
import re
import unicodedata
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from app.config import settings
from app.models.yolo_detector import YOLODetector
from app.models.tcn_classifier import ThreatClassifier
from app.utils.video_processor import VideoProcessor
from app.ws.progress import manager
from app.schemas.response import ProcessResponse, ErrorResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["detection"])

yolo_detector = None
tcn_classifier = None
video_processor = VideoProcessor()


def secure_filename_local(filename: str) -> str:
    filename = unicodedata.normalize('NFKD', filename).encode('ascii', 'ignore').decode('ascii')
    filename = re.sub(r'[^\w.\-]', '_', filename)
    return filename.strip('._')[:255]


def get_yolo_detector() -> YOLODetector:
    global yolo_detector
    if yolo_detector is None:
        yolo_detector = YOLODetector(
            model_path=str(settings.MODEL_PATH),
            conf_threshold=settings.CONF_THRESHOLD
        )
        yolo_detector.load_model()
    return yolo_detector


def get_tcn_classifier() -> ThreatClassifier:
    global tcn_classifier
    if tcn_classifier is None:
        tcn_classifier = ThreatClassifier(model_path=settings.TCN_MODEL_PATH)
    return tcn_classifier


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in settings.ALLOWED_EXTENSIONS


def validate_video_magic(file_bytes: bytes) -> bool:
    if len(file_bytes) < 12:
        return False
    if file_bytes[:4] == b'\x00\x00\x00\x18' and b'ftyp' in file_bytes[:12]:
        return True
    if file_bytes[:4] == b'RIFF' and b'AVI' in file_bytes[:8]:
        return True
    if file_bytes[:4] == b'\x00\x00\x00\x14' and b'ftyp' in file_bytes[:12]:
        return True
    return False


@router.websocket("/ws/progress/{job_id}")
async def progress_ws(job_id: str, ws: WebSocket):
    await manager.connect(job_id, ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(job_id)


@router.post("/upload", response_model=ProcessResponse)
async def upload_video(video: UploadFile = File(...)):
    logger.info("Upload request received")

    if not video.filename or not allowed_file(video.filename):
        raise HTTPException(status_code=400, detail=f"Invalid file format. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}")

    job_id = str(uuid.uuid4())
    filename = secure_filename_local(video.filename)
    input_path = settings.UPLOAD_DIR / f"{job_id}_{filename}"
    output_filename = f"processed_{job_id}.webm"
    output_path = settings.OUTPUT_DIR / output_filename

    try:
        content = await video.read()

        if len(content) > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(status_code=413, detail="File too large. Maximum size is 500MB.")

        if not validate_video_magic(content):
            raise HTTPException(status_code=400, detail="File does not appear to be a valid video.")

        input_path.write_bytes(content)

        logger.info(f"Processing video: {filename} (job: {job_id})")

        detector = get_yolo_detector()
        classifier = get_tcn_classifier()

        loop = asyncio.get_running_loop()
        stats, actual_output_path = await loop.run_in_executor(
            None,
            lambda: detector.detect_and_annotate_video(
                str(input_path), str(output_path),
                classifier, video_processor, job_id, manager, loop
            )
        )

        actual_filename = Path(actual_output_path).name

        await manager.send_progress(job_id, {
            "job_id": job_id, "step": "done",
            "progress": 100, "message": "Processing complete!"
        })

        result = ProcessResponse(
            success=True,
            job_id=job_id,
            output_video=actual_filename,
            stats={
                'total_frames': stats['total_frames'],
                'total_detections': stats['total_detections'],
                'threat_frames': stats['threat_frames'],
                'non_threat_frames': stats['non_threat_frames'],
                'avg_confidence': round(stats['avg_confidence'], 3),
                'avg_threat_prob': round(stats['avg_threat_prob'], 3),
                'threat_percentage': round((stats['threat_frames'] / max(stats['total_frames'], 1)) * 100, 1),
                'categories': stats.get('categories', {})
            }
        )

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing video: {e}", exc_info=True)

        try:
            if input_path.exists():
                await asyncio.sleep(0.5)
                input_path.unlink(missing_ok=True)
        except Exception as cleanup_err:
            logger.warning(f"Failed to clean up input file: {cleanup_err}")

        try:
            if output_path.exists():
                await asyncio.sleep(0.5)
                output_path.unlink(missing_ok=True)
        except Exception as cleanup_err:
            logger.warning(f"Failed to clean up output file: {cleanup_err}")

        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@router.get("/download/{filename}")
async def download_video(filename: str):
    file_path = (settings.OUTPUT_DIR / filename).resolve()
    if not str(file_path).startswith(str(settings.OUTPUT_DIR.resolve())):
        raise HTTPException(status_code=400, detail="Invalid filename")
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    return FileResponse(
        path=str(file_path),
        media_type="video/webm",
        filename=filename
    )
