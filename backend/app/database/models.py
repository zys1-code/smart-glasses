from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass
class ArtifactRecord:
    """文物结构化记录，数据库层的统一数据载体。"""

    artifact_id: str
    name: str
    era: str = ""
    summary: str = ""
    background: str = ""
    location: str = ""
    reference_image: str | None = None

    def to_dict(self) -> dict:
        return asdict(self)
