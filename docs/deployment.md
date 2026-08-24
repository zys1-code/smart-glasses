# 部署步骤

## 一、后端部署

### 1. 准备环境

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，按需修改：

```ini
DATABASE_URL=sqlite:///./data/shanxiaobo.db
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_API_KEY=sk-xxx
LLM_MODEL=deepseek-chat
ASR_MODEL=small
TTS_VOICE=zh-CN-XiaoxiaoNeural
```

### 3. 初始化数据库并导入样例数据

```bash
python scripts/init_db.py
```

### 4. 启动服务

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

浏览器访问 `http://127.0.0.1:8000/docs` 查看 Swagger 文档。

## 二、ESP32-S3 固件烧录

### 1. 准备工具

- Arduino IDE（安装 ESP32 开发板支持）或 PlatformIO。
- 安装依赖库：`esp32-camera`、`WebSockets`、`ArduinoJson`。

### 2. 配置

编辑 `firmware/esp32-s3/src/config.h`：

```cpp
#define WIFI_SSID "museum-wifi"
#define WIFI_PASSWORD "password"
#define BACKEND_HOST "192.168.1.10"
#define BACKEND_PORT 8000
```

### 3. 烧录

选择开发板 `ESP32S3 Dev Module`，开启 PSRAM，配置摄像头引脚与 I2S 麦克风引脚，上传代码。

## 三、导入文物数据

样例数据位于 `data/artifacts_sample.json`，初始化脚本会自动导入。接入真实数据库时，替换 `backend/app/database` 中的连接配置即可，接口保持不变。

```bash
python scripts/init_db.py --source data/artifacts_sample.json
```

## 四、联调顺序

1. 启动后端，确认 `/healthz` 返回 `ok`。
2. 用 `curl` 上传一张图片，验证识别接口。
3. 用文字提问验证问答链路。
4. 烧录固件，配置 WiFi 与后端地址，进行端到端联调。
