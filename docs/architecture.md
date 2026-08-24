# 系统架构

## 总体分层

```mermaid
flowchart TB
    subgraph Device["设备层：ESP32-S3 眼镜端"]
        CAM[摄像头拍照]
        MIC[麦克风拾音]
        SPK[I2S 功放 + 微型扬声器]
        NET[WiFi 传输]
    end

    subgraph Backend["后端服务层：Python / FastAPI"]
        API[HTTP / WebSocket API]
        REC[图像识别<br/>YOLO / ORB]
        DB[文物数据库访问]
        ASR[语音转文字]
        RAG[RAG 限定上下文]
        LLM[大模型问答]
        TTS[语音合成]
    end

    subgraph Data["数据与模型层"]
        STORE[(SQLite / MySQL)]
        MODELS[DeepSeek / Qwen<br/>Whisper / Edge-TTS]
    end

    CAM --> NET --> API
    MIC --> NET --> API
    API --> REC --> DB
    API --> ASR --> RAG --> LLM --> TTS --> API
    API --> NET --> SPK
    DB --> STORE
    RAG --> STORE
    LLM --> MODELS
    ASR --> MODELS
    TTS --> MODELS
```

## 模块职责

### 设备层（ESP32-S3）

| 模块 | 职责 | 复用方向 |
| --- | --- | --- |
| `camera_capture` | 拍照并编码为 JPEG | `espressif/esp32-camera` |
| `wifi_manager` | 连接展厅 WiFi，维持连接 | Arduino `WiFi` |
| `http_client` | 上传图片、上传音频、拉取音频 | `HTTPClient` |
| `audio_input` | I2S 麦克风采集音频 | ESP32 `I2S` |
| `speaker_output` | I2S 输出 PCM 到 MAX98357A 功放 | ESP32 原生 I2S 驱动 |

设备端**不运行**任何模型，只做采集、传输与播放。

### 后端服务层（Python）

| 模块 | 职责 |
| --- | --- |
| `api` | 对外提供 REST 与 WebSocket 接口 |
| `recognition` | 文物识别，返回文物唯一 ID |
| `database` | 文物结构化数据的读写，SQLite / MySQL 双实现 |
| `asr` | 语音转文字（Faster-Whisper） |
| `llm` | RAG 上下文构造 + LLM 调用（DeepSeek / Qwen） |
| `tts` | 文字转语音（Edge-TTS） |

### 数据与模型层

- SQLite：本地原型，单文件，便于部署。
- MySQL：生产环境，通过同一数据访问接口切换。
- 外部模型：DeepSeek / Qwen（OpenAI 兼容 API）、Faster-Whisper、Edge-TTS。

## 数据流

### 识别流程

1. 眼镜端拍照，得到 JPEG。
2. 通过 `POST /api/v1/recognize` 上传图片。
3. 后端识别模块返回文物唯一 ID。
4. 后端查询数据库，返回结构化文物资料。

### 问答流程

1. 眼镜端采集用户语音，上传音频。
2. 后端 ASR 转文字。
3. 后端读取“当前文物 ID”对应的资料，构造 RAG 上下文。
4. LLM 仅基于该文物资料回答。
5. TTS 合成 PCM 音频，通过 WebSocket 下发，眼镜端经 I2S 功放播放。

## 关键设计约束

- 用户只能针对“当前识别到的这一件文物”提问，会话状态记录在眼镜端提交的 `artifact_id`。
- 输出仅音频，无 AR 字幕。
- 文物资料以数据库为准，LLM 只做受限生成，不补充库外史料。
