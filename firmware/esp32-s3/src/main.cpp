#include <Arduino.h>

#include "audio_input.h"
#include "camera_capture.h"
#include "config.h"
#include "http_client.h"
#include "speaker_output.h"
#include "websocket_client.h"
#include "wifi_manager.h"

AudioInput audio_input;
SpeakerOutput speaker_output;
PcmStreamClient pcm_stream;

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
  speaker_output.begin();
  pcm_stream.begin(&speaker_output);
  Serial.println("ready");
}

void loop() {
  pcm_stream.loop();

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

    String artifact_id = extract_artifact_id(resp);
    if (artifact_id.length() > 0) {
      const size_t max_len = 44 + AUDIO_SAMPLE_RATE * AUDIO_RECORD_SECONDS * sizeof(int16_t);
      uint8_t* wav = static_cast<uint8_t*>(malloc(max_len));
      if (wav != nullptr) {
        size_t wav_len = audio_input.record(wav, max_len);
        pcm_stream.send_audio(artifact_id.c_str(), wav, wav_len);
        free(wav);
      }
    }
  }
  delay(10);
}
