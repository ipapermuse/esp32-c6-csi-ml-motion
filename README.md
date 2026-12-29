# ESP32-C6 CSI ML Motion + Camera-Zone Validation

Wi-Fi CSI motion detection on a bare ESP32-C6 using ESPectre
(built into ESPHome 2026.10+), running the **ML neural-network
detector** (`high_accuracy`), validated against camera zone-diff
ground truth. The camera is a calibration instrument only: the goal
is a standalone CSI detector that needs no camera installed.

用一顆 ESP32-C6 做 Wi-Fi CSI 移動偵測，跑 ESPectre 的
**ML 神經網路偵測器**（`high_accuracy`），並用攝影機分區變化量
當標準答案驗證。攝影機只是校準工具，目標是拿掉攝影機也能獨立準確判斷。

## Why ML instead of the statistical detector / 為什麼用 ML
- `lightweight` (statistical/MVS): triggers when disturbance exceeds
  a threshold. Low threshold catches weak outdoor loitering but
  false-positives; high threshold misses it.
- `high_accuracy` (ML): a trained neural network recognizes the
  shape of human movement vs noise/pets/appliances. No boot
  calibration, probability-scale threshold (default 0.5).

- `lightweight`（統計式）：擾動超過門檻就觸發，門檻低誤報、
  門檻高漏報，永遠在取捨。
- `high_accuracy`（ML）：神經網路分辨人走動與噪聲/寵物的
  訊號長相，免開機校準，門檻是機率尺度（預設 0.5）。

## Layout / 內容
- `esphome/c6-wifi-motion.yaml` - ESPHome config, ML by default
- `esphome/secrets.example.yaml` - copy to `secrets.yaml`, fill in
- `monitor/monitor.py` - continuous CSI + camera-zone fusion logger
- `monitor/collect.py` - synchronized sample collector for calibration
- `monitor/run-monitor.sh` - watchdog that restarts the monitor
- `docs/CALIBRATION.md` - method, measured baselines, labeling rules
- `examples/samples.example.jsonl` - example labeled samples

## Quick start / 快速開始
1. Copy `esphome/secrets.example.yaml` to `esphome/secrets.yaml` and fill it in.
2. Flash: `esphome run esphome/c6-wifi-motion.yaml`
3. Confirm the motion/score entities appear in Home Assistant.
4. Run the validator:
   ```bash
   pip install -r monitor/requirements.txt
   export HA_URL=http://homeassistant.local:8123
   export HA_TOKEN=YOUR_LONG_LIVED_TOKEN
   export CAMERA_ENTITY=camera.front_door
   cd monitor && ./run-monitor.sh
   ```
5. Tune `DOOR_ZONE` / `INDOOR_ZONE` to your camera view, then
   calibrate per `docs/CALIBRATION.md`.

## Measured results / 實測結果
Cat-only baseline: CSI score 0.0, motion off. Outdoor walking
detected at score 0.1226 with door-zone diff 2.74. Door entry
score 0.9994. Indoor walking saturates CSI (0.81-0.9999), which is
why camera labels are needed to measure standalone accuracy.
Full data in `docs/CALIBRATION.md`.

只有貓時 CSI score 0.0 不誤報；門外走動 score 0.1226 抓到；
進門 score 0.9994；門內走動 CSI 飽和。完整數據見
`docs/CALIBRATION.md`。

## Contact / 聯絡
ipaper@muse.ai

## License
MIT
