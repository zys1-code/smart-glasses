from __future__ import annotations

from pathlib import Path


class EdgeTTS:
    """基于 Edge-TTS 的语音合成，输出 mp3。"""

    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural", output_dir: str = "data/audio") -> None:
        self._voice = voice
        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

    async def synthesize(self, text: str, audio_id: str) -> str:
        import edge_tts

        out_path = self._output_dir / f"{audio_id}.mp3"
        communicate = edge_tts.Communicate(text, self._voice)
        await communicate.save(str(out_path))
        return str(out_path)
