from __future__ import annotations

import hashlib

from .base import Recognizer


class MockRecognizer(Recognizer):
    """无模型时的占位识别器，按图片哈希稳定映射到样例文物 ID。"""

    def __init__(self, candidates: list[str] | None = None) -> None:
        self._candidates = candidates or [f"A{i:04d}" for i in range(1, 11)]

    def recognize(self, image: bytes) -> str | None:
        if not image:
            return None
        digest = hashlib.sha1(image).hexdigest()
        return self._candidates[int(digest, 16) % len(self._candidates)]
