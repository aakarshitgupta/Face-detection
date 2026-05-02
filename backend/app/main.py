from fastapi import Depends, FastAPI, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.connection_manager import StreamConnectionManager
from app.database import SessionLocal, get_session, init_db
from app.face_detection import FaceDetector
from app.frame_codec import FrameDecodeError, decode_image_data, encode_jpeg_data_url
from app.frame_processor import FrameProcessor
from app.repository import RoiRepository
from app.schemas import IngestFrame, RoiCreate, RoiRead, StreamFrame

settings = get_settings()
app = FastAPI(title="Face ROI Streaming API", version="1.0.0")
manager = StreamConnectionManager()
detector = FaceDetector()
processor = FrameProcessor(detector)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup() -> None:
    await init_db()


@app.on_event("shutdown")
async def shutdown() -> None:
    detector.close()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/rois", response_model=list[RoiRead])
async def list_rois(
    limit: int = Query(default=100, ge=1, le=500),
    session: AsyncSession = Depends(get_session),
) -> list[RoiRead]:
    rows = await RoiRepository(session).list_recent(limit)
    return [RoiRead.model_validate(row) for row in rows]


@app.websocket("/ws/stream")
async def stream_feed(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.websocket("/ws/ingest")
async def ingest_feed(websocket: WebSocket) -> None:
    await websocket.accept()
    async with SessionLocal() as session:
        repository = RoiRepository(session)
        while True:
            try:
                payload = await websocket.receive_json()
                frame = IngestFrame.model_validate(payload)
                image = decode_image_data(frame.image, settings.max_frame_bytes)
                annotated, detected_roi = processor.process(image)

                roi_read = None
                if detected_roi is not None:
                    created = await repository.create(
                        RoiCreate(
                            frame_id=frame.frame_id,
                            timestamp_ms=frame.timestamp_ms,
                            x=detected_roi.x,
                            y=detected_roi.y,
                            width=detected_roi.width,
                            height=detected_roi.height,
                            confidence=detected_roi.confidence,
                            detector=detected_roi.detector,
                        )
                    )
                    roi_read = RoiRead.model_validate(created)

                stream_frame = StreamFrame(
                    frame_id=frame.frame_id,
                    timestamp_ms=frame.timestamp_ms,
                    image=encode_jpeg_data_url(annotated),
                    roi=roi_read,
                )
                await manager.broadcast(stream_frame)
                await websocket.send_json({"ok": True, "frame_id": frame.frame_id})
            except WebSocketDisconnect:
                break
            except (ValidationError, FrameDecodeError) as exc:
                await websocket.send_json({"ok": False, "error": str(exc)})

