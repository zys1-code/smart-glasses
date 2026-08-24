# ESP32-S3 眼镜端固件

眼镜端只负责：摄像头拍照、麦克风拾音、WiFi 传输、I2S 功放播放。不运行任何模型。

## 依赖库

- `esp32-camera`：摄像头采集。
- `WebSockets`：接收后端下发的 PCM 音频流。
- `ArduinoJson`：构造 WebSocket 消息。

## 音频链路

- 麦克风：XIAO-S3 Sense 板载 I2S 数字麦克风（MSM261D3526H1CPM）采集语音。
- 播放：后端通过 WebSocket 下发 16kHz 单声道 16-bit PCM，固件经 I2S 输出到 MAX98357A 功放，驱动微型扬声器。

## 配置

编辑 `src/config.h`：

- 设置 `WIFI_SSID` / `WIFI_PASSWORD`
- 设置 `BACKEND_HOST` / `BACKEND_PORT`
- 按硬件接线调整摄像头与 I2S 麦克风引脚

## 编译烧录（PlatformIO）

```bash
cd firmware/esp32-s3
pio run -t upload
pio device monitor
```

## 编译烧录（Arduino IDE）

1. 安装 ESP32 开发板支持。
2. 安装 `esp32-camera`、`WebSockets` 与 `ArduinoJson` 库。
3. 打开 `src/main.cpp` 所在目录，选择 `ESP32S3 Dev Module`。
4. 开启 PSRAM，上传。

## 工作流程

1. 按下触发按键拍照。
2. 固件通过 WiFi 上传图片到 `/api/v1/recognize`。
3. 收到 `artifact_id` 与文物信息。
4. 用户语音提问，固件通过 WebSocket 上传音频到 `/ws/session`。
5. 后端返回 PCM 音频流，固件经 I2S 功放播放讲解。
