# ESP32-S3 眼镜端固件

眼镜端只负责：摄像头拍照、麦克风拾音、WiFi 传输、蓝牙 A2DP 播放。不运行任何模型。

## 依赖库

- `esp32-camera`：摄像头采集。
- `ESP32-A2DP`：蓝牙音频播放。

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
2. 安装 `esp32-camera` 与 `ESP32-A2DP` 库。
3. 打开 `src/main.cpp` 所在目录，选择 `ESP32S3 Dev Module`。
4. 开启 PSRAM，上传。

## 工作流程

1. 按下触发按键拍照。
2. 固件通过 WiFi 上传图片到 `/api/v1/recognize`。
3. 收到 `artifact_id` 与文物信息。
4. 用户语音提问，固件上传音频到 `/api/v1/ask`。
5. 下载后端返回的音频，通过蓝牙 A2DP 播放讲解。
