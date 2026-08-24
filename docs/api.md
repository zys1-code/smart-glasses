# API 文档

服务默认地址：`http://127.0.0.1:8000`。

## 1. 上传图片识别

`POST /api/v1/recognize`

**入参**

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | 是 | JPEG 图片 |
| `device_id` | string | 否 | 眼镜设备编号 |

**出参**

```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "artifact_id": "A0001",
    "artifact": {
      "name": "青铜爵",
      "era": "商代晚期",
      "summary": "用于盛酒与温酒的青铜礼器。",
      "background": "爵是商周时期重要的酒器与礼器。",
      "location": "第一展厅 · 青铜器区 · 3号展柜"
    }
  }
}
```

## 2. 查询文物信息

`GET /api/v1/artifacts/{artifact_id}`

**出参**：同识别接口中的 `artifact` 对象。

## 3. 语音问答（HTTP）

`POST /api/v1/ask`

**入参**

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `artifact_id` | string | 是 | 当前识别到的文物 ID |
| `audio` | file | 否 | 语音提问（与 `text` 二选一） |
| `text` | string | 否 | 文字提问（与 `audio` 二选一） |
| `device_id` | string | 否 | 眼镜设备编号 |

**出参**

```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "artifact_id": "A0001",
    "question": "这件文物是什么年代的？",
    "answer": "根据馆藏资料，这件青铜爵属于商代晚期。"
  }
}
```

该接口只返回文字答案；语音讲解音频由 WebSocket 下发。

## 4. WebSocket 音频问答

`WS /ws/session?device_id=glass-001`

客户端发送：

```json
{"type": "audio", "artifact_id": "A0001", "payload": "<base64 wav>"}
```

或：

```json
{"type": "text", "artifact_id": "A0001", "text": "它有什么历史背景？"}
```

服务端先返回文字 `answer`，随后下发 PCM 二进制帧（`s16le`，16kHz，单声道），供眼镜端 I2S 功放播放。

## 5. 健康检查

`GET /healthz`

```json
{"status": "ok"}
```
