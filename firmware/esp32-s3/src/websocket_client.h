#pragma once

#include <Arduino.h>
#include <ArduinoJson.h>
#include <WebSocketsClient.h>
#include <base64.h>

#include "config.h"
#include "speaker_output.h"

// 连接后端 /ws/session，发送语音提问并接收 PCM 音频流。
class PcmStreamClient {
 public:
  void begin(SpeakerOutput* speaker) {
    speaker_ = speaker;
    String path = String("/ws/session?device_id=") + DEVICE_ID;
    ws_.begin(BACKEND_HOST, BACKEND_PORT, path);
    ws_.onEvent([this](WStype_t type, uint8_t* payload, size_t length) {
      this->_onEvent(type, payload, length);
    });
  }

  void loop() {
    ws_.loop();
  }

  bool connected() const {
    return ws_.isConnected();
  }

  void send_audio(const char* artifact_id, const uint8_t* wav, size_t len) {
    String encoded = base64::encode(wav, len);
    JsonDocument doc;
    doc["type"] = "audio";
    doc["artifact_id"] = artifact_id;
    doc["payload"] = encoded;
    String out;
    serializeJson(doc, out);
    ws_.sendTXT(out);
  }

  void send_text(const char* artifact_id, const char* question) {
    JsonDocument doc;
    doc["type"] = "text";
    doc["artifact_id"] = artifact_id;
    doc["text"] = question;
    String out;
    serializeJson(doc, out);
    ws_.sendTXT(out);
  }

 private:
  void _onEvent(WStype_t type, uint8_t* payload, size_t length) {
    if (type == WStype_BIN && speaker_ != nullptr) {
      speaker_->play(payload, length);
    }
  }

  WebSocketsClient ws_;
  SpeakerOutput* speaker_ = nullptr;
};
