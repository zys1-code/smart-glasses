# 通信协议（ESP32 <-> 后端）

## 传输方式

- 图片上传：HTTP `multipart/form-data`。
- 语音问答与音频下发：WebSocket，音频以 PCM 二进制帧下发。
- 所有 HTTP 接口返回 JSON，统一错误格式。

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

### 3. 语音问答（HTTP，仅返回文字）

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
  "artifact_id": "A0001",
  "question": "这件文物是什么年代的？",
  "answer": "根据馆藏资料，这件青铜爵属于商代晚期。"
}
```

语音回答的音频不通过该接口返回，而是通过 WebSocket 下发。

## WebSocket 协议

`WS /ws/session?device_id=glass-001`

客户端发送消息类型（文本帧，JSON）：

```json
{"type": "audio", "artifact_id": "A0001", "payload": "<base64 wav>"}
{"type": "text", "artifact_id": "A0001", "text": "它有什么历史背景？"}
```

服务端下发消息：

```json
{"type": "answer", "artifact_id": "A0001", "question": "...", "answer": "..."}
{"type": "error", "message": "..."}
```

服务端在 `answer` 之后，以**二进制帧**下发 PCM 音频流：

```text
format: s16le
sample_rate: 16000
channels: 1
```

眼镜端收到二进制帧后，直接通过 I2S 输出到 MAX98357A 功放播放。

## 错误码

| code | 含义 |
| --- | --- |
| 40001 | 识别失败或未识别到文物 |
| 40002 | 文物不存在 |
| 40003 | 缺少提问内容 |
| 40004 | ASR / LLM / TTS 链路失败 |
| 50000 | 服务器内部错误 |
