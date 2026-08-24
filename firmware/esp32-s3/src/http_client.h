#pragma once

#include <Arduino.h>
#include <HTTPClient.h>

// 上传 JPEG 图片到识别接口，返回响应体字符串。
inline String http_upload_image(const char* host, uint16_t port, const char* device_id,
                                const uint8_t* data, size_t len) {
  HTTPClient http;
  String url = String("http://") + host + ":" + String(port) + "/api/v1/recognize";
  http.begin(url);
  http.addHeader("Content-Type", "multipart/form-data; boundary=ShanXiaoBo");

  String head = "--ShanXiaoBo\r\nContent-Disposition: form-data; name=\"device_id\"\r\n\r\n";
  head += device_id;
  head += "\r\n--ShanXiaoBo\r\nContent-Disposition: form-data; name=\"file\"; filename=\"shot.jpg\"\r\n";
  head += "Content-Type: image/jpeg\r\n\r\n";
  String tail = "\r\n--ShanXiaoBo--\r\n";

  size_t body_len = head.length() + len + tail.length();
  uint8_t* body = static_cast<uint8_t*>(malloc(body_len));
  if (body == nullptr) {
    http.end();
    return "";
  }
  memcpy(body, head.c_str(), head.length());
  memcpy(body + head.length(), data, len);
  memcpy(body + head.length() + len, tail.c_str(), tail.length());

  int code = http.POST(body, body_len);
  String resp = code == 200 ? http.getString() : "";
  free(body);
  http.end();
  return resp;
}
