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

## 3. 语音问答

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
    "answer": "根据馆藏资料，这件青铜爵属于商代晚期。",
    "audio_url": "/api/v1/audio/xxxx.wav"
  }
}
```

## 4. 下载合成音频

`GET /api/v1/audio/{audio_id}`

返回音频文件二进制，`Content-Type: audio/wav`。

## 5. 健康检查

`GET /healthz`

```json
{"status": "ok"}
```
