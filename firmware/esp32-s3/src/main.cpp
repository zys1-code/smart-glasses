#include <Arduino.h>

#include "audio_input.h"
#include "bluetooth_audio.h"
#include "camera_capture.h"
#include "config.h"
#include "http_client.h"
#include "wifi_manager.h"

AudioInput audio_input;
BluetoothAudio bluetooth_audio;

// 从识别响应中提取 artifact_id（原型使用轻量字符串解析，生产建议引入 ArduinoJson）。
String extract_artifact_id(const String& json) {
  const String key = "\"artifact_id\":\"";
  int start = json.indexOf(key);
  if (start < 0) {
    return "";
  }
  start += key.length();
  int end = json.indexOf('"', start);
  return end < 0 ? "" : json.substring(start, end);
}

void ask_and_play(const String& artifact_id) {
  // 采集固定时长语音。
  const size_t max_len = 44 + AUDIO_SAMPLE_RATE * AUDIO_RECORD_SECONDS * sizeof(int16_t);
  uint8_t* wav = static_cast<uint8_t*>(malloc(max_len));
  if (wav == nullptr) {
    return;
  }
  size_t wav_len = audio_input.record(wav, max_len);
  String resp = http_upload_audio(BACKEND_HOST, BACKEND_PORT, DEVICE_ID, artifact_id.c_str(), wav, wav_len);
  free(wav);
  Serial.println(resp);

  // 解析 audio_url 并下载。此处仅保留下载入口，完整蓝牙播放需接入 MP3 解码与 A2DP source。
  const String key = "\"audio_url\":\"";
  int start = resp.indexOf(key);
  if (start >= 0) {
    start += key.length();
    int end = resp.indexOf('"', start);
    String path = end < 0 ? "" : resp.substring(start, end);
    uint8_t* audio = nullptr;
    size_t audio_len = 0;
    if (http_download(BACKEND_HOST, BACKEND_PORT, path.c_str(), &audio, &audio_len)) {
      Serial.printf("downloaded audio %u bytes\n", (unsigned)audio_len);
      // TODO: 解码 MP3 为 PCM 后，通过 BluetoothA2DPSource 写入耳机播放。
      free(audio);
    }
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIGGER_BUTTON_PIN, INPUT_PULLUP);

  if (!wifi_connect(WIFI_SSID, WIFI_PASSWORD)) {
    Serial.println("wifi connect failed");
    return;
  }
  if (!camera_init()) {
    Serial.println("camera init failed");
    return;
  }
  audio_input.begin();
  bluetooth_audio.begin();
  Serial.println("ready");
}

void loop() {
  // 按下按键触发一次讲解流程。
  if (digitalRead(TRIGGER_BUTTON_PIN) == LOW) {
    delay(50);
    while (digitalRead(TRIGGER_BUTTON_PIN) == LOW) {
      delay(10);
    }

    camera_fb_t* fb = camera_capture();
    if (fb == nullptr) {
      Serial.println("capture failed");
      return;
    }
    String resp = http_upload_image(BACKEND_HOST, BACKEND_PORT, DEVICE_ID, fb->buf, fb->len);
    camera_release(fb);
    Serial.println(resp);

    String artifact_id = extract_artifact_id(resp);
    if (artifact_id.length() > 0) {
      ask_and_play(artifact_id);
    }
  }
  delay(100);
}
