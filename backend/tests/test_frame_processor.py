from PIL import Image

from app.frame_processor import FrameProcessor
from app.roi import DetectedRoi


class StubDetector:
    def detect(self, image: Image.Image) -> DetectedRoi:
        return DetectedRoi(x=2, y=2, width=10, height=10, confidence=0.9)


def test_process_draws_roi_rectangle() -> None:
    image = Image.new("RGB", (24, 24), "black")
    processor = FrameProcessor(StubDetector())  # type: ignore[arg-type]

    annotated, roi = processor.process(image)

    assert roi is not None
    assert roi.x == 2
    assert annotated.getpixel((2, 2)) == (0, 255, 90)
