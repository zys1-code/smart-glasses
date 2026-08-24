#pragma once

#include <Arduino.h>
#include <driver/i2s.h>

#include "config.h"

// 将采集到的 16-bit PCM 打包成 WAV，便于后端直接解析。
inline void write_wav_header(uint8_t* buf, uint32_t data_len, uint32_t sample_rate) {
  const char riff[4] = {'R', 'I', 'F', 'F'};
  const char wave[4] = {'W', 'A', 'V', 'E'};
  const char fmt[4] = {'f', 'm', 't', ' '};
  const char data[4] = {'d', 'a', 't', 'a'};

  uint32_t byte_rate = sample_rate * 1 * 16 / 8;
  memcpy(buf, riff, 4);
  uint32_t chunk_size = 36 + data_len;
  memcpy(buf + 4, &chunk_size, 4);
  memcpy(buf + 8, wave, 4);
  memcpy(buf + 12, fmt, 4);
  uint32_t fmt_size = 16;
  memcpy(buf + 16, &fmt_size, 4);
  uint16_t audio_format = 1;
  memcpy(buf + 20, &audio_format, 2);
  uint16_t channels = 1;
  memcpy(buf + 22, &channels, 2);
  memcpy(buf + 24, &sample_rate, 4);
  memcpy(buf + 28, &byte_rate, 4);
  uint16_t block_align = channels * 16 / 8;
  memcpy(buf + 32, &block_align, 2);
  uint16_t bits_per_sample = 16;
  memcpy(buf + 34, &bits_per_sample, 2);
  memcpy(buf + 36, data, 4);
  memcpy(buf + 40, &data_len, 4);
}

class AudioInput {
 public:
  bool begin() {
    i2s_config_t cfg;
    cfg.mode = static_cast<i2s_mode_t>(I2S_MODE_MASTER | I2S_MODE_RX);
    cfg.sample_rate = AUDIO_SAMPLE_RATE;
    cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
    cfg.channel_format = I2S_CHANNEL_FMT_ONLY_LEFT;
    cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
    cfg.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
    cfg.dma_buf_count = 4;
    cfg.dma_buf_len = 256;
    cfg.use_apll = false;
    cfg.tx_desc_auto_clear = false;
    cfg.fixed_mclk = 0;

    i2s_pin_config_t pin_cfg;
    pin_cfg.bck_io_num = I2S_MIC_SCK;
    pin_cfg.ws_io_num = I2S_MIC_WS;
    pin_cfg.data_out_num = I2S_PIN_NO_CHANGE;
    pin_cfg.data_in_num = I2S_MIC_SD;

    return i2s_driver_install(I2S_NUM_0, &cfg, 0, nullptr) == ESP_OK &&
           i2s_set_pin(I2S_NUM_0, &pin_cfg) == ESP_OK;
  }

  size_t record(uint8_t* buffer, size_t capacity) {
    size_t bytes_read = 0;
    size_t total_samples = AUDIO_SAMPLE_RATE * AUDIO_RECORD_SECONDS;
    size_t pcm_bytes = total_samples * sizeof(int16_t);
    write_wav_header(buffer, pcm_bytes, AUDIO_SAMPLE_RATE);
    size_t offset = 44;
    while (offset + 256 <= capacity && offset - 44 < pcm_bytes) {
      size_t got = 0;
      if (i2s_read(I2S_NUM_0, buffer + offset, 256, &got, portMAX_DELAY) != ESP_OK) {
        break;
      }
      offset += got;
      bytes_read += got;
    }
    return offset;
  }
};
