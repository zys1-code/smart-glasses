from __future__ import annotations

import tempfile


class WhisperASR:
    """基于 Faster-Whisper 的语音转文字。"""

    def __init__(self, model_size: str = "small") -> None:
        self._model_size = model_size
        self._model = None

    def _ensure_model(self):
        if self._model is None:
            from faster_whisper import WhisperModel

            self._model = WhisperModel(self._model_size, device="cpu", compute_type="int8")
        return self._model

    def transcribe(self, audio: bytes, language: str = "zh") -> str:
        model = self._ensure_model()
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio)
            tmp_path = tmp.name
        try:
            segments, _info = model.transcribe(tmp_path, language=language)
            return "".join(seg.text for seg in segments).strip()
        finally:
            import os

            os.unlink(tmp_path)
