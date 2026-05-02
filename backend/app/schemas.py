from datetime import datetime

from pydantic import BaseModel, Field


class IngestFrame(BaseModel):
    frame_id: str = Field(min_length=1, max_length=128)
    timestamp_ms: int = Field(ge=0)
    image: str = Field(min_length=1)


class RoiBase(BaseModel):
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    confidence: float = Field(ge=0, le=1)
    detector: str


class RoiCreate(RoiBase):
    frame_id: str
    timestamp_ms: int


class RoiRead(RoiCreate):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class StreamFrame(BaseModel):
    frame_id: str
    timestamp_ms: int
    image: str
    roi: RoiRead | None

