from __future__ import annotations

from pathlib import Path

from .base import Recognizer


class OrbMatcher(Recognizer):
    """基于 ORB 特征匹配的识别器，无需训练。参考图命名为 {artifact_id}.jpg。"""

    def __init__(self, reference_dir: str, match_threshold: float = 0.12) -> None:
        import cv2

        self._cv2 = cv2
        self._orb = cv2.ORB_create(nfeatures=800)
        self._matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        self._threshold = match_threshold
        self._references: dict[str, list] = {}
        self._load_references(Path(reference_dir))

    def _load_references(self, directory: Path) -> None:
        if not directory.exists():
            return
        for path in directory.glob("*.jpg") + directory.glob("*.png"):
            img = self._cv2.imread(str(path), self._cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            keypoints, descriptors = self._orb.detectAndCompute(img, None)
            if descriptors is not None:
                self._references[path.stem] = (img, descriptors)

    def recognize(self, image: bytes) -> str | None:
        if not self._references:
            return None
        import numpy as np

        arr = np.frombuffer(image, dtype=np.uint8)
        query = self._cv2.imdecode(arr, self._cv2.IMREAD_GRAYSCALE)
        if query is None:
            return None
        _, query_desc = self._orb.detectAndCompute(query, None)
        if query_desc is None:
            return None

        best_id, best_score = None, 0.0
        for artifact_id, (_, ref_desc) in self._references.items():
            matches = self._matcher.match(query_desc, ref_desc)
            score = len(matches) / max(len(ref_desc), 1)
            if score > best_score:
                best_id, best_score = artifact_id, score

        return best_id if best_score >= self._threshold else None
