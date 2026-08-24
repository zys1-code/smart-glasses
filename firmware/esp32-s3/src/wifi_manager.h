#pragma once

#include <WiFi.h>

inline bool wifi_connect(const char* ssid, const char* password) {
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED) {
    if (millis() - start > 15000) {
      return false;
    }
    delay(300);
  }
  return true;
}
