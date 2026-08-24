from __future__ import annotations

import os
from dataclasses import dataclass


def _get(key: str, default: str = "") -> str:
    return os.environ.get(key, default).strip() or default


@dataclass(frozen=True)
class Settings:
    """从环境变量读取配置，提供合理默认值。"""

    database_url: str = _get("DATABASE_URL", "sqlite:///./data/shanxiaobo.db")
    recognizer: str = _get("RECOGNIZER", "mock")
    yolo_model_path: str = _get("YOLO_MODEL_PATH", "models/yolo_artifacts.pt")
    orb_reference_dir: str = _get("ORB_REFERENCE_DIR", "data/reference_images")

    llm_base_url: str = _get("LLM_BASE_URL", "https://api.deepseek.com/v1")
    llm_api_key: str = _get("LLM_API_KEY", "")
    llm_model: str = _get("LLM_MODEL", "deepseek-chat")

    asr_model: str = _get("ASR_MODEL", "small")
    tts_voice: str = _get("TTS_VOICE", "zh-CN-XiaoxiaoNeural")

    host: str = _get("HOST", "0.0.0.0")
    port: int = int(_get("PORT", "8000"))


settings = Settings()
