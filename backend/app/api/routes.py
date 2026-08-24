from __future__ import annotations

import asyncio
import base64
import json

from fastapi import APIRouter, File, Form, Request, UploadFile, WebSocket, WebSocketDisconnect

from app.database.models import ArtifactRecord
from app.llm.rag import build_rag_prompt
from app.schemas import ApiResponse, Artifact, AskData, RecognizeData

router = APIRouter()


def _to_artifact(record: ArtifactRecord) -> Artifact:
    return Artifact(
        artifact_id=record.artifact_id,
        name=record.name,
        era=record.era,
        summary=record.summary,
        background=record.background,
        location=record.location,
    )


def _answer(websocket_or_request, record: ArtifactRecord, question: str) -> str:
    llm = getattr(websocket_or_request.app.state, "llm", None)
    if llm is None:
        return f"根据馆藏资料，这件文物是“{record.name}”，属于{record.era}。{record.summary}"
    system, user = build_rag_prompt(record, question)
    return llm.complete(system, user)


@router.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@router.post("/api/v1/recognize", response_model=ApiResponse)
async def recognize(
    request: Request,
    file: UploadFile = File(...),
    device_id: str = Form(default="unknown"),
) -> ApiResponse:
    image = await file.read()
    artifact_id = request.app.state.recognizer.recognize(image)
    if not artifact_id:
        return ApiResponse(code=40001, message="recognition failed")

    record = request.app.state.repo.get(artifact_id)
    if record is None:
        return ApiResponse(code=40002, message="artifact not found")

    request.app.state.sessions.set_artifact(device_id, artifact_id)
    return ApiResponse(
        data=RecognizeData(artifact_id=artifact_id, artifact=_to_artifact(record)).model_dump()
    )


@router.get("/api/v1/artifacts/{artifact_id}", response_model=ApiResponse)
def get_artifact(request: Request, artifact_id: str) -> ApiResponse:
    record = request.app.state.repo.get(artifact_id)
    if record is None:
        return ApiResponse(code=40002, message="artifact not found")
    return ApiResponse(data=_to_artifact(record).model_dump())


@router.post("/api/v1/ask", response_model=ApiResponse)
async def ask(
    request: Request,
    artifact_id: str = Form(...),
    text: str | None = Form(default=None),
    device_id: str = Form(default="unknown"),
    audio: UploadFile | None = File(default=None),
) -> ApiResponse:
    """HTTP 文字/语音问答，仅返回文字答案；音频通过 WebSocket 下发。"""
    record = request.app.state.repo.get(artifact_id)
    if record is None:
        return ApiResponse(code=40002, message="artifact not found")

    if audio is not None:
        question = await asyncio.to_thread(request.app.state.asr.transcribe, await audio.read())
    elif text:
        question = text
    else:
        return ApiResponse(code=40003, message="question is required")

    answer = _answer(request, record, question)
    request.app.state.sessions.set_artifact(device_id, artifact_id)
    return ApiResponse(
        data=AskData(artifact_id=artifact_id, question=question, answer=answer).model_dump()
    )


@router.websocket("/ws/session")
async def websocket_session(websocket: WebSocket) -> None:
    await websocket.accept()
    device_id = websocket.query_params.get("device_id", "unknown")
    try:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                break
            if message.get("text") is None:
                continue
            await _handle_ws_text(websocket, device_id, json.loads(message["text"]))
    except WebSocketDisconnect:
        pass


async def _handle_ws_text(websocket: WebSocket, device_id: str, data: dict) -> None:
    msg_type = data.get("type")
    artifact_id = data.get("artifact_id")
    if not artifact_id:
        await websocket.send_json({"type": "error", "message": "artifact_id required"})
        return

    record = websocket.app.state.repo.get(artifact_id)
    if record is None:
        await websocket.send_json({"type": "error", "message": "artifact not found"})
        return

    if msg_type == "audio":
        audio = base64.b64decode(data.get("payload", ""))
        question = await asyncio.to_thread(websocket.app.state.asr.transcribe, audio)
    elif msg_type == "text":
        question = data.get("text", "")
    else:
        await websocket.send_json({"type": "error", "message": "unsupported type"})
        return

    answer = _answer(websocket, record, question)
    websocket.app.state.sessions.set_artifact(device_id, artifact_id)
    await websocket.send_json(
        {
            "type": "answer",
            "artifact_id": artifact_id,
            "question": question,
            "answer": answer,
        }
    )

    try:
        pcm = await websocket.app.state.tts.synthesize_pcm(answer)
        await websocket.send_bytes(pcm)
    except Exception:  # noqa: BLE001 - TTS 失败不影响文字答案
        await websocket.send_json({"type": "error", "message": "tts failed"})
