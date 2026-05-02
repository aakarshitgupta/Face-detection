# Real-Time Face Detection Video Streaming System

Containerized FastAPI + React application for ingesting a browser video feed, detecting a single face, drawing an axis-aligned ROI bounding box without OpenCV, storing ROI data in PostgreSQL, and streaming annotated frames plus ROI data back to the frontend.

## Quick Start

Prerequisites:

- Docker Desktop
- A browser with webcam access

Run:

```bash
docker compose up --build
```

Open:

- Deployed frontend: https://face-detection-ten-beta.vercel.app/
- Frontend: http://localhost:3000
- Backend health: http://localhost:8000/health
- API docs: http://localhost:8000/docs

The frontend asks for camera permission, sends JPEG frames to the backend, displays the annotated stream, and polls ROI history.

## Deployment

Live frontend:

```text
https://face-detection-ten-beta.vercel.app/
```

For a split free deployment, host the React app on Vercel and the FastAPI backend on a WebSocket-capable service such as Render. Configure the frontend environment variables in Vercel:

```text
VITE_API_BASE_URL=https://your-backend-host.example.com
VITE_WS_BASE_URL=wss://your-backend-host.example.com
```

Configure the backend environment:

```text
DATABASE_URL=postgresql+asyncpg://...
CORS_ORIGINS=https://face-detection-ten-beta.vercel.app
MAX_FRAME_BYTES=2500000
```

After changing the backend URL, redeploy the Vercel project so the browser bundle points at the correct API and WebSocket host.

## API Contract

The system exposes the requested three application endpoints:

| Endpoint | Type | Purpose |
| --- | --- | --- |
| `/ws/ingest` | WebSocket | Receives frontend video frames as JSON messages containing base64 JPEG data |
| `/ws/stream` | WebSocket | Serves annotated frames and matching ROI metadata to subscribed frontends |
| `/api/rois` | REST GET | Returns persisted ROI rows, newest first |

Additional operational endpoint:

| Endpoint | Type | Purpose |
| --- | --- | --- |
| `/health` | REST GET | Container health/readiness check |

### Ingest Message

```json
{
  "frame_id": "1690000000000",
  "timestamp_ms": 1690000000000,
  "image": "data:image/jpeg;base64,..."
}
```

### Stream Message

```json
{
  "frame_id": "1690000000000",
  "timestamp_ms": 1690000000000,
  "image": "data:image/jpeg;base64,...",
  "roi": {
    "id": 1,
    "x": 120,
    "y": 80,
    "width": 150,
    "height": 150,
    "confidence": 0.92,
    "detector": "mediapipe-face-detection"
  }
}
```

If no face is detected, `roi` is `null` and the original frame is still streamed.

## Architecture

![Architecture](docs/architecture.png)

High-level flow:

1. React captures webcam frames with `getUserMedia`.
2. Frames are encoded as JPEG data URLs and sent to `/ws/ingest`.
3. FastAPI decodes each frame with Pillow.
4. MediaPipe Face Detection identifies the assumed single face. No OpenCV Python APIs are used.
5. Pillow draws the ROI rectangle.
6. ROI data is inserted into PostgreSQL.
7. Annotated frames and ROI payloads are broadcast to `/ws/stream` clients.
8. Historical ROI data is exposed via `/api/rois`.

## Design Choices

- **FastAPI**: clear WebSocket and REST support, strong typing with Pydantic.
- **PostgreSQL**: appropriate relational store for timestamped ROI observations and future querying/reporting.
- **MediaPipe**: proven face detector without relying on OpenCV Python library usage.
- **Pillow**: frame decoding and ROI drawing without OpenCV.
- **React + Vite**: small frontend with webcam capture and live stream rendering.
- **Docker Compose**: one command starts frontend, backend, and database.

## Database Schema

`roi_detections`

| Column | Type | Notes |
| --- | --- | --- |
| `id` | integer | Primary key |
| `frame_id` | string | Frontend-generated frame identifier |
| `timestamp_ms` | bigint | Browser timestamp |
| `x` | integer | ROI left coordinate in pixels |
| `y` | integer | ROI top coordinate in pixels |
| `width` | integer | ROI width in pixels |
| `height` | integer | ROI height in pixels |
| `confidence` | float | Detector confidence |
| `detector` | string | Detector implementation name |
| `created_at` | timestamp | Server-side insertion time |

## Development

Backend:

```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements-dev.txt
pytest
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Security & Error Handling

- WebSocket payload size is capped in the backend.
- Images must be valid JPEG/PNG data URLs or base64 image bytes.
- Invalid frames return structured errors over the ingest WebSocket.
- CORS origins are configurable with `CORS_ORIGINS`.
- Database credentials are supplied through environment variables in Compose.
- The app stores ROI metadata only, not raw frames.

## AI Collaboration Attestation

This project was generated with assistance from OpenAI Codex. Codex was used to scaffold the FastAPI backend, React frontend, Docker configuration, tests, documentation, and architecture diagram. Design decisions and implementation were kept deliberately pragmatic for the assignment constraints, especially the no-OpenCV requirement.
