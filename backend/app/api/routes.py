from __future__ import annotations

import uuid

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile, WebSocket
from fastapi.responses import FileResponse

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
    recognizer = request.app.state.recognizer
    artifact_id = recognizer.recognize(image)
    if not artifact_id:
        return ApiResponse(code=40001, message="recognition failed")

    record = request.app.state.repo.get(artifact_id)
    if record is None:
        return ApiResponse(code=40002, message="artifact not found")

    request.app.state.sessions.set_artifact(device_id, artifact_id)
    return ApiResponse(
        data=RecognizeData(
            artifact_id=artifact_id, artifact=_to_artifact(record)
        ).model_dump()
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
    record = request.app.state.repo.get(artifact_id)
    if record is None:
        return ApiResponse(code=40002, message="artifact not found")

    if audio is not None:
        question = request.app.state.asr.transcribe(await audio.read())
    elif text:
        question = text
    else:
        return ApiResponse(code=40003, message="question is required")

    llm = getattr(request.app.state, "llm", None)
    if llm is None:
        # 未配置 LLM Key 时的规则回退，保证链路可跑通。
        answer = f"根据馆藏资料，这件文物是“{record.name}”，属于{record.era}。{record.summary}"
    else:
        system, user = build_rag_prompt(record, question)
        answer = llm.complete(system, user)

    audio_id = uuid.uuid4().hex
    audio_url: str | None = None
    try:
        await request.app.state.tts.synthesize(answer, audio_id)
        audio_url = f"/api/v1/audio/{audio_id}.mp3"
    except Exception:  # noqa: BLE001 - TTS 失败不应阻断问答结果
        audio_url = None
    request.app.state.sessions.set_artifact(device_id, artifact_id)

    return ApiResponse(
        data=AskData(
            artifact_id=artifact_id,
            question=question,
            answer=answer,
            audio_url=audio_url,
        ).model_dump()
    )


@router.get("/api/v1/audio/{audio_id}")
def get_audio(request: Request, audio_id: str) -> FileResponse:
    path = request.app.state.tts._output_dir / audio_id
    if not path.exists():
        raise HTTPException(status_code=404, detail="audio not found")
    return FileResponse(path, media_type="audio/mpeg")


@router.websocket("/ws/session")
async def websocket_session(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            message = await websocket.receive_json()
            msg_type = message.get("type")
            if msg_type == "image":
                # 简化：WebSocket 图像帧需要 base64 解码。
                import base64

                payload = base64.b64decode(message.get("payload", ""))
                artifact_id = websocket.app.state.recognizer.recognize(payload)
                if artifact_id:
                    record = websocket.app.state.repo.get(artifact_id)
                    await websocket.send_json(
                        {
                            "type": "recognized",
                            "artifact_id": artifact_id,
                            "artifact": record.to_dict() if record else None,
                        }
                    )
                else:
                    await websocket.send_json({"type": "error", "message": "recognition failed"})
            else:
                await websocket.send_json({"type": "error", "message": "unsupported type"})
    except Exception as exc:  # noqa: BLE001
        await websocket.close(code=1011, reason=str(exc))
