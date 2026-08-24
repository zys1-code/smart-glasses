from __future__ import annotations


class SessionStore:
    """记录每个眼镜设备当前识别到的文物 ID。"""

    def __init__(self) -> None:
        self._current: dict[str, str] = {}

    def set_artifact(self, device_id: str, artifact_id: str) -> None:
        self._current[device_id] = artifact_id

    def get_artifact(self, device_id: str) -> str | None:
        return self._current.get(device_id)
