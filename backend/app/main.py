from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router
from app.asr.whisper_asr import WhisperASR
from app.config import settings
from app.database.mysql_repo import MySQLArtifactRepository
from app.database.sqlite_repo import SQLiteArtifactRepository
from app.llm.openai_compat import OpenAICompatLLM
from app.recognition.mock_recognizer import MockRecognizer
from app.recognition.orb_matcher import OrbMatcher
from app.recognition.yolo_detector import YoloDetector
from app.session import SessionStore
from app.tts.edge_tts import EdgeTTS


def _build_repo():
    if settings.database_url.startswith("mysql"):
        return MySQLArtifactRepository(settings.database_url)
    path = settings.database_url.replace("sqlite:///", "")
    return SQLiteArtifactRepository(path)


def _build_recognizer():
    if settings.recognizer == "orb":
        return OrbMatcher(settings.orb_reference_dir)
    if settings.recognizer == "yolo":
        return YoloDetector(settings.yolo_model_path)
    return MockRecognizer()


def create_app() -> FastAPI:
    app = FastAPI(title="山小博智能讲解眼镜后端", version="0.1.0")
    app.state.repo = _build_repo()
    app.state.recognizer = _build_recognizer()
    app.state.asr = WhisperASR(settings.asr_model)
    app.state.tts = EdgeTTS(settings.tts_voice)
    app.state.sessions = SessionStore()

    # 未配置 API Key 时保持 llm 为 None，由路由走规则回退。
    app.state.llm = (
        OpenAICompatLLM(settings.llm_base_url, settings.llm_api_key, settings.llm_model)
        if settings.llm_api_key
        else None
    )

    app.include_router(router)
    return app


app = create_app()
