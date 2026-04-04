import logging
import asyncio
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.config import settings
from app.api.upload import router as upload_router
from app.api.health import router as health_router
from app.ws.progress import manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT])


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Drone Detection System")
    logger.info(f"Model path: {settings.MODEL_PATH}")
    logger.info(f"Upload dir: {settings.UPLOAD_DIR}")
    logger.info(f"Output dir: {settings.OUTPUT_DIR}")

    yield

    logger.info("Shutting down...")
    manager.active_connections.clear()
    manager._queues.clear()

    async def cleanup_old_files(directory: Path, hours: int):
        import time
        now = time.time()
        cutoff = now - (hours * 3600)
        if directory.exists():
            for f in directory.iterdir():
                if f.is_file() and f.stat().st_mtime < cutoff:
                    try:
                        f.unlink()
                        logger.info(f"Cleaned up old file: {f}")
                    except Exception as e:
                        logger.warning(f"Failed to cleanup {f}: {e}")

    await cleanup_old_files(settings.UPLOAD_DIR, settings.CLEANUP_HOURS)
    await cleanup_old_files(settings.OUTPUT_DIR, settings.CLEANUP_HOURS)


app = FastAPI(
    title="Drone Detection API",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=429,
        content={"error": "Rate limit exceeded. Please try again later."}
    )


app.include_router(upload_router)
app.include_router(health_router)

if settings.OUTPUT_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(settings.OUTPUT_DIR.parent)), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
