#pragma once

#include <BluetoothA2DPSink.h>

// 原型阶段先以 A2DP sink 打通蓝牙链路。
// 若眼镜端需要把后端音频发给耳机，请改用 BluetoothA2DPSource，
// 并接入 MP3 解码与重采样后喂入 PCM 数据。
class BluetoothAudio {
 public:
  void begin(const char* name = "ShanXiaoBo") {
    a2dp_.start(name);
  }

  bool is_connected() const {
    return a2dp_.is_connected();
  }

 private:
  BluetoothA2DPSink a2dp_;
};
