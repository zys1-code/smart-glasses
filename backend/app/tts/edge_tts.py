from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path


class EdgeTTS:
    """基于 Edge-TTS 的语音合成，输出 16kHz 单声道 16-bit PCM。"""

    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural", sample_rate: int = 16000) -> None:
        self._voice = voice
        self._sample_rate = sample_rate

    async def synthesize_pcm(self, text: str) -> bytes:
        """合成语音并转换为原始 PCM（s16le）字节流。"""
        import edge_tts

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            mp3_path = tmp_dir / "out.mp3"
            pcm_path = tmp_dir / "out.pcm"

            communicate = edge_tts.Communicate(text, self._voice)
            await communicate.save(str(mp3_path))

            # ffmpeg 将 mp3 转为 16kHz / mono / s16le 原始 PCM。
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(mp3_path),
                    "-ar",
                    str(self._sample_rate),
                    "-ac",
                    "1",
                    "-f",
                    "s16le",
                    str(pcm_path),
                ],
                check=True,
                capture_output=True,
            )
            return pcm_path.read_bytes()
