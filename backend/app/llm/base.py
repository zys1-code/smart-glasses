from __future__ import annotations

from abc import ABC, abstractmethod


class LLM(ABC):
    """大模型调用接口。"""

    @abstractmethod
    def complete(self, system: str, user: str) -> str:
        raise NotImplementedError
