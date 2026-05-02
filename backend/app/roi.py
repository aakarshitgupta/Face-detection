from dataclasses import dataclass


@dataclass(frozen=True)
class DetectedRoi:
    x: int
    y: int
    width: int
    height: int
    confidence: float
    detector: str = "mediapipe-face-detection"

