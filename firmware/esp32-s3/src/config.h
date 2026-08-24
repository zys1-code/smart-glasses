#pragma once

// WiFi 与后端配置（部署时按实际环境修改）
#define WIFI_SSID "museum-wifi"
#define WIFI_PASSWORD "change-me"
#define BACKEND_HOST "192.168.1.10"
#define BACKEND_PORT 8000
#define DEVICE_ID "glass-001"

// OV2640 摄像头引脚（不同开发板需按接线调整）
#define CAM_PIN_PWDN -1
#define CAM_PIN_RESET -1
#define CAM_PIN_XCLK 15
#define CAM_PIN_SIOD 4
#define CAM_PIN_SIOC 5
#define CAM_PIN_Y9 16
#define CAM_PIN_Y8 17
#define CAM_PIN_Y7 18
#define CAM_PIN_Y6 12
#define CAM_PIN_Y5 10
#define CAM_PIN_Y4 8
#define CAM_PIN_Y3 9
#define CAM_PIN_Y2 11
#define CAM_PIN_VSYNC 6
#define CAM_PIN_HREF 7
#define CAM_PIN_PCLK 13

// I2S 数字麦克风引脚（示例，按硬件调整）
#define I2S_MIC_SCK 41
#define I2S_MIC_WS 42
#define I2S_MIC_SD 2

// 触发拍照的按键
#define TRIGGER_BUTTON_PIN 0

// 音频参数
#define AUDIO_SAMPLE_RATE 16000
#define AUDIO_RECORD_SECONDS 5
