from __future__ import annotations

from pydantic import BaseModel, Field


class Artifact(BaseModel):
    """文物结构化资料，全部字段以数据库为准。"""

    artifact_id: str
    name: str
    era: str = ""
    summary: str = ""
    background: str = ""
    location: str = ""


class ApiResponse(BaseModel):
    code: int = 0
    message: str = "ok"
    data: dict | list | None = None


class RecognizeData(BaseModel):
    artifact_id: str
    artifact: Artifact


class AskData(BaseModel):
    artifact_id: str
    question: str
    answer: str
    audio_url: str | None = None


class AskForm(BaseModel):
    artifact_id: str
    text: str | None = Field(default=None, description="文字提问，与 audio 二选一")
    device_id: str | None = None
