from __future__ import annotations

from .base import Recognizer


class YoloDetector(Recognizer):
    """基于 Ultralytics YOLO 的识别器。类别名需与文物 artifact_id 一致。"""

    def __init__(self, model_path: str, confidence: float = 0.5) -> None:
        from ultralytics import YOLO

        self._model = YOLO(model_path)
        self._confidence = confidence

    def recognize(self, image: bytes) -> str | None:
        import numpy as np

        arr = np.frombuffer(image, dtype=np.uint8)
        results = self._model(arr, verbose=False)
        if not results or results[0].boxes is None:
            return None

        best_id, best_conf = None, 0.0
        for box in results[0].boxes:
            conf = float(box.conf[0])
            if conf < self._confidence or conf <= best_conf:
                continue
            cls_id = int(box.cls[0])
            best_conf = conf
            best_id = results[0].names.get(cls_id, str(cls_id))
        return best_id
