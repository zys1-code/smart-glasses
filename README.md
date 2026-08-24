# 山小博（ShanXiaoBo）

面向博物馆的 ESP32-S3 智能讲解眼镜原型。眼镜端只负责图像采集、拾音和 I2S 功放音频播放；文物识别、数据库查询、语音转写、限定上下文的 AI 问答与语音合成全部在后端服务器完成。

> 软件原型优先：本仓库不包含 PCB 设计与硬件底层驱动，仅提供 ESP32-S3 固件（Arduino 框架）与 Python 后端服务的可运行骨架。

## 核心能力

- 文物识别：ESP32-S3 摄像头拍照并通过 WiFi 上传，后端使用 YOLO（本馆文物数据集）或 ORB 特征匹配得到文物唯一 ID。
- 结构化讲解：以数据库内真实资料为准，返回文物名称、年代、简介、历史背景与展品位置，杜绝大模型编造史料。
- 限定上下文问答：语音提问 -> ASR -> 仅注入“当前文物”资料作为 RAG 上下文 -> LLM 回答 -> TTS 合成 PCM -> I2S 功放播放。
- 交互约束：用户只能针对“当前识别到的这一件文物”提问，仅音频输出，无 AR 字幕。
- 数据库：预留 SQLite（本地）与 MySQL（生产）两套接入接口，支持 100-1000 件文物。
- 扩展预留：离线模式与真实博物馆数据库接入接口已在设计中留好。

## 系统架构

```text
┌────────────────────────────┐        WiFi         ┌────────────────────────────────────┐
│  ESP32-S3 眼镜端           │  ────────────────>  │  后端服务（Python / FastAPI）       │
│  - 摄像头拍照              │   HTTP / WebSocket  │  - 图像识别（YOLO / ORB）           │
│  - 麦克风拾音              │  <────────────────  │  - 文物数据库（SQLite / MySQL）     │
│  - I2S 功放 + 微型扬声器    │   JSON / PCM 音频流 │  - ASR -> RAG(LLM) -> TTS(PCM)     │
└────────────────────────────┘                     └───────────────┬────────────────────┘
                                                                    │
                                                    ┌───────────────▼────────────────────┐
                                                    │ 文物数据库 / 外部模型服务          │
                                                    │ - SQLite / MySQL                   │
                                                    │ - DeepSeek / Qwen（OpenAI 兼容）    │
                                                    │ - Faster-Whisper / Edge-TTS        │
                                                    └────────────────────────────────────┘
```

完整架构、模块职责与数据流见 [docs/architecture.md](docs/architecture.md)。

## 硬件清单

| 模块 | 说明 |
| --- | --- |
| 主控 | ESP32-S3（推荐带 PSRAM 的型号） |
| 摄像头 | OV2640 / OV3660（通过 CSI 接口） |
| 麦克风 | I2S 数字麦克风（如 INMP441） |
| 音频采集 | XIAO-S3 Sense 板载 I2S 数字麦克风 |
| 音频输出 | MAX98357A I2S 功放 + 微型扬声器 |
| 供电 | 锂电池 + 充放电管理 |

## 目录结构

```text
.
├── backend/                 # Python 后端服务
│   ├── app/
│   │   ├── api/             # HTTP / WebSocket 路由
│   │   ├── recognition/     # 文物识别（YOLO / ORB）
│   │   ├── database/        # SQLite / MySQL 数据访问
│   │   ├── asr/             # 语音转文字
│   │   ├── llm/             # RAG 与 LLM 调用
│   │   ├── tts/             # 语音合成
│   │   └── main.py          # 服务入口
│   ├── scripts/             # 数据初始化脚本
│   └── tests/               # 接口测试
├── firmware/esp32-s3/       # ESP32-S3 固件（Arduino）
│   └── src/
├── data/                    # 样例文物数据
└── docs/                    # 项目文档
```

## 快速开始

### 后端

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python scripts/init_db.py          # 初始化 SQLite 并导入样例数据
uvicorn app.main:app --reload
```

服务默认监听 `http://127.0.0.1:8000`，接口文档见 [docs/api.md](docs/api.md)。

### 固件

使用 Arduino IDE 或 PlatformIO 打开 `firmware/esp32-s3`，在 `src/config.h` 中配置 WiFi 与后端地址后烧录。详见 [docs/deployment.md](docs/deployment.md) 与 [firmware/esp32-s3/README.md](firmware/esp32-s3/README.md)。

## 文档索引

- [系统架构](docs/architecture.md)
- [通信协议（ESP32 <-> 后端）](docs/protocol.md)
- [API 文档](docs/api.md)
- [部署步骤](docs/deployment.md)
- [风险分析](docs/risk.md)
- [后续迭代方向](docs/roadmap.md)
- [可复用开源项目调研](docs/reusable-projects.md)

## 免责声明

本仓库为软件原型，识别与问答能力依赖实际数据集、模型权重与后端模型服务的接入配置，需要自行替换为真实文物数据与 API Key 后使用。
