# Ultralytics YOLO + TCN Airborne Threat Detection System

Real-time vision system for detecting and classifying airborne threats using Ultralytics YOLO and Temporal Convolutional Networks. Migrated from Flask to FastAPI with a React + TypeScript dashboard.

## Architecture

- **Backend**: FastAPI (Python) with WebSocket real-time progress
- **Frontend**: React 18 + TypeScript + Tailwind CSS
- **ML**: Ultralytics YOLO object detection + TCN threat classification
- **Local dev**: Docker Compose

## Quick Start (Docker)

```bash
# 1. Place your model weights
cp your-model.pt checkpoints/best.pt

# 2. Start everything
cd docker
docker compose up --build

# 3. Open browser
# Frontend: http://localhost:5173
# API docs:  http://localhost:8000/docs
```

## Quick Start (Local)

### Backend

```bash
# Use Python 3.10 or 3.11 for local development
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── main.py             # FastAPI entry point
│   │   ├── config.py           # Settings (pydantic-settings)
│   │   ├── api/                # REST routes
│   │   ├── ws/                 # WebSocket progress
│   │   ├── models/             # YOLO + TCN
│   │   ├── utils/              # Video processing
│   │   └── schemas/            # Pydantic models
│   └── requirements.txt
├── frontend/                   # React + TS dashboard
│   ├── src/
│   │   ├── components/         # UI components
│   │   ├── hooks/              # WebSocket + upload hooks
│   │   ├── pages/              # Route pages
│   │   ├── context/            # React Context state
│   │   └── types/              # TypeScript types
│   └── package.json
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── checkpoints/                # Model weights
└── .env.example
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/upload` | Upload video for processing |
| GET | `/api/download/{filename}` | Download processed video |
| GET | `/api/health` | Health check |
| WS | `/ws/progress/{job_id}` | Real-time progress updates |

## Bug Fixes Applied

- Hardcoded Windows path → relative path with env override
- TCN model graceful fallback to heuristic classifier
- Auto-detect class names from loaded model
- Force VP9 codec for browser-compatible video output
- WebSocket real-time progress instead of blocking upload
- Proper file cleanup and error handling
- Rate limiting on upload endpoint
- Magic-byte video validation

## Environment Variables

See `.env.example` for all configurable options.
