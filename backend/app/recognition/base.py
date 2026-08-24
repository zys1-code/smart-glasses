from __future__ import annotations

from abc import ABC, abstractmethod


class Recognizer(ABC):
    """文物识别器接口。输入 JPEG 字节，返回文物 ID；未识别到返回 None。"""

    @abstractmethod
    def recognize(self, image: bytes) -> str | None:
        raise NotImplementedError
