from typing import Protocol

from PIL import Image, ImageDraw

from app.roi import DetectedRoi


class Detector(Protocol):
    def detect(self, image: Image.Image) -> DetectedRoi | None:
        ...


class FrameProcessor:
    def __init__(self, detector: Detector):
        self.detector = detector

    def process(self, image: Image.Image) -> tuple[Image.Image, DetectedRoi | None]:
        roi = self.detector.detect(image)
        annotated = image.copy()
        if roi is not None:
            draw = ImageDraw.Draw(annotated)
            draw.rectangle(
                [roi.x, roi.y, roi.x + roi.width, roi.y + roi.height],
                outline=(0, 255, 90),
                width=4,
            )
        return annotated, roi
