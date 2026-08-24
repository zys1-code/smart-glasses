from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.database.models import ArtifactRecord  # noqa: E402

client = TestClient(app)


@pytest.fixture(autouse=True)
def seed_repo() -> None:
    source = Path(__file__).resolve().parents[2] / "data" / "artifacts_sample.json"
    records = json.loads(source.read_text(encoding="utf-8"))
    for item in records:
        app.state.repo.upsert(ArtifactRecord(**item))
    yield


def test_healthz() -> None:
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_recognize_and_ask() -> None:
    # 使用 MockRecognizer，按图片哈希映射到样例文物。
    image = b"fake-jpeg-bytes-for-testing"
    resp = client.post(
        "/api/v1/recognize",
        files={"file": ("test.jpg", image, "image/jpeg")},
        data={"device_id": "glass-test"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["artifact_id"]

    artifact_id = data["artifact_id"]
    ask = client.post(
        "/api/v1/ask",
        data={"artifact_id": artifact_id, "text": "它是什么年代的？", "device_id": "glass-test"},
    )
    assert ask.status_code == 200
    assert ask.json()["data"]["answer"]
