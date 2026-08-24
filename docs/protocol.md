# 通信协议（ESP32 <-> 后端）

## 传输方式

- 图片与音频上传：HTTP `multipart/form-data`，便于 ESP32 使用 `HTTPClient` 实现。
- 实时音频流：可选 WebSocket，用于降低多次问答的往返延迟。
- 所有接口返回 JSON，统一错误格式。

## 通用响应

成功：

```json
{"code": 0, "message": "ok", "data": {}}
```

失败：

```json
{"code": 40001, "message": "recognition failed", "data": null}
```

## HTTP 接口

### 1. 上传图片识别

`POST /api/v1/recognize`

请求：

```http
Content-Type: multipart/form-data
device_id: glass-001
file: <jpeg bytes>
```

响应 `data`：

```json
{
  "artifact_id": "A0001",
  "artifact": {
    "name": "青铜爵",
    "era": "商代晚期",
    "summary": "用于盛酒与温酒的青铜礼器。",
    "background": "爵是商周时期重要的酒器与礼器，常见于贵族墓葬。",
    "location": "第一展厅 · 青铜器区 · 3号展柜"
  }
}
```

### 2. 查询文物信息

`GET /api/v1/artifacts/{artifact_id}`

响应 `data` 同识别接口中的 `artifact` 字段。

### 3. 语音问答

`POST /api/v1/ask`

请求（二选一）：

```http
Content-Type: multipart/form-data
device_id: glass-001
artifact_id: A0001
audio: <audio bytes>          # 语音提问
# 或 text: 这件文物是什么年代的？
```

响应 `data`：

```json
{
  "question": "这件文物是什么年代的？",
  "answer": "根据馆藏资料，这件青铜爵属于商代晚期。",
  "artifact_id": "A0001",
  "audio_url": "/api/v1/audio/a1b2c3d4.wav"
}
```

眼镜端随后下载 `audio_url` 指向的音频并蓝牙播放。

## WebSocket 协议

`WS /ws/session?device_id=glass-001`

客户端发送消息类型：

```json
{"type": "image", "artifact_id": null, "payload": "<base64 jpeg>"}
{"type": "audio", "artifact_id": "A0001", "payload": "<base64 audio>"}
{"type": "text", "artifact_id": "A0001", "payload": "它有什么历史背景？"}
```

服务端下发消息类型：

```json
{"type": "recognized", "artifact_id": "A0001", "artifact": {...}}
{"type": "answer", "artifact_id": "A0001", "question": "...", "answer": "..."}
{"type": "audio", "format": "wav", "payload": "<base64 audio>"}
{"type": "error", "message": "..."}
```

## 错误码

| code | 含义 |
| --- | --- |
| 40001 | 识别失败或未识别到文物 |
| 40002 | 文物不存在 |
| 40003 | 缺少 `artifact_id`，无法进行受限问答 |
| 40004 | ASR / LLM / TTS 链路失败 |
| 50000 | 服务器内部错误 |
