# 可复用开源项目调研

## 文物识别

- [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics)：YOLO 训练与推理框架，用于训练本馆文物数据集。**直接复用**。
- OpenCV ORB：`cv2.ORB_create` 实现特征匹配，无需训练即可作为轻量备选方案。**直接复用**。
- [DominikBoenisch/Training-the-Archive](https://github.com/DominikBoenisch/Training-the-Archive)：博物馆藏品与机器学习结合的研究项目，可借鉴数据处理思路。

## RAG 与文物问答

- [run-llama/llama_index](https://github.com/run-llama/llama_index)：RAG 框架，可用于构造限定上下文的检索与生成。本原型用轻量自实现，生产可迁移。
- [labring/FastGPT](https://github.com/labring/FastGPT)：知识库问答平台，可借鉴其 RAG 工作流，但整体偏重，不建议在 ESP32 原型中直接引入。

## ESP32 摄像头与上传

- [espressif/esp32-camera](https://github.com/espressif/esp32-camera)：官方摄像头驱动，支持 OV2640/OV3660。**直接复用**。
- [mudassar-tamboli/ESP32-OV7670-WebSocket-Camera](https://github.com/mudassar-tamboli/ESP32-OV7670-WebSocket-Camera)：ESP32 摄像头 WebSocket 上传示例，可参考帧上传逻辑。

## ESP32 蓝牙音频

- [pschatzmann/ESP32-A2DP](https://github.com/pschatzmann/ESP32-A2DP)：ESP32 蓝牙 A2DP 库，支持 Arduino 与 PlatformIO。**直接复用**。
- [WillyBilly06/esp32-a2dp-sink-with-LDAC-APTX-AAC](https://github.com/WillyBilly06/esp32-a2dp-sink-with-LDAC-APTX-AAC)：带 LDAC/APTX/AAC 的 A2DP sink 示例，可参考高质量音频配置。

## ASR 与 TTS

- [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)：Whisper 加速推理，用于中文语音转文字。**直接复用**。
- [rany2/edge-tts](https://github.com/rany2/edge-tts)：微软 Edge 在线 TTS，无需 API Key，适合原型阶段。**直接复用**。

## 复用建议

| 模块 | 推荐方案 | 复用方式 |
| --- | --- | --- |
| 识别 | YOLO（主）+ ORB（备选） | 引入库 / 调用 |
| RAG | 轻量自实现 + 资料注入 | 逻辑参考 |
| 摄像头 | esp32-camera | 直接引入 |
| 蓝牙音频 | ESP32-A2DP | 直接引入 |
| ASR | faster-whisper | 直接引入 |
| TTS | edge-tts | 直接引入 |
