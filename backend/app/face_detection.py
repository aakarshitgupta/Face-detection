import mediapipe as mp
import numpy as np
from PIL import Image

from app.roi import DetectedRoi


class FaceDetector:
    def __init__(self, min_detection_confidence: float = 0.5):
        self._detector = mp.solutions.face_detection.FaceDetection(
            model_selection=0,
            min_detection_confidence=min_detection_confidence,
        )

    def detect(self, image: Image.Image) -> DetectedRoi | None:
        width, height = image.size
        result = self._detector.process(np.asarray(image))
        if not result.detections:
            return None

        detection = max(result.detections, key=lambda item: item.score[0])
        bbox = detection.location_data.relative_bounding_box

        x = max(0, int(round(bbox.xmin * width)))
        y = max(0, int(round(bbox.ymin * height)))
        right = min(width, int(round((bbox.xmin + bbox.width) * width)))
        bottom = min(height, int(round((bbox.ymin + bbox.height) * height)))

        roi_width = max(1, right - x)
        roi_height = max(1, bottom - y)

        return DetectedRoi(
            x=x,
            y=y,
            width=roi_width,
            height=roi_height,
            confidence=float(detection.score[0]),
        )

    def close(self) -> None:
        self._detector.close()
