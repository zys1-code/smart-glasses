from __future__ import annotations

from abc import ABC, abstractmethod

from .models import ArtifactRecord


class ArtifactRepository(ABC):
    """文物数据访问接口，SQLite 与 MySQL 共用。"""

    @abstractmethod
    def get(self, artifact_id: str) -> ArtifactRecord | None:
        raise NotImplementedError

    @abstractmethod
    def upsert(self, record: ArtifactRecord) -> None:
        raise NotImplementedError

    @abstractmethod
    def list(self, limit: int = 100, offset: int = 0) -> list[ArtifactRecord]:
        raise NotImplementedError

    @abstractmethod
    def count(self) -> int:
        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        raise NotImplementedError
