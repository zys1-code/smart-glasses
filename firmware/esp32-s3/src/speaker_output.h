#pragma once

#include <Arduino.h>
#include <driver/i2s.h>

#include "config.h"

// 通过 I2S 输出到 MAX98357A 功放，驱动板载微型扬声器播放 PCM。
class SpeakerOutput {
 public:
  bool begin() {
    i2s_config_t cfg;
    cfg.mode = static_cast<i2s_mode_t>(I2S_MODE_MASTER | I2S_MODE_TX);
    cfg.sample_rate = AUDIO_SAMPLE_RATE;
    cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
    cfg.channel_format = I2S_CHANNEL_FMT_ONLY_LEFT;
    cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
    cfg.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
    cfg.dma_buf_count = 4;
    cfg.dma_buf_len = 256;
    cfg.use_apll = false;
    cfg.tx_desc_auto_clear = true;
    cfg.fixed_mclk = 0;

    i2s_pin_config_t pin_cfg;
    pin_cfg.bck_io_num = I2S_SPK_BCLK;
    pin_cfg.ws_io_num = I2S_SPK_LRC;
    pin_cfg.data_out_num = I2S_SPK_DIN;
    pin_cfg.data_in_num = I2S_PIN_NO_CHANGE;

    if (i2s_driver_install(I2S_NUM_1, &cfg, 0, nullptr) != ESP_OK) {
      return false;
    }
    if (i2s_set_pin(I2S_NUM_1, &pin_cfg) != ESP_OK) {
      return false;
    }

    // MAX98357A 的 SD 引脚拉高使能功放。
    pinMode(I2S_SPK_SD, OUTPUT);
    digitalWrite(I2S_SPK_SD, HIGH);
    return true;
  }

  size_t play(const uint8_t* pcm, size_t len) {
    size_t written = 0;
    if (i2s_write(I2S_NUM_1, pcm, len, &written, portMAX_DELAY) != ESP_OK) {
      return 0;
    }
    return written;
  }

  void set_volume(uint8_t volume) {
    // MAX98357A 本身无寄存器音量控制，原型预留应用层数字增益接口。
    (void)volume;
  }
};
