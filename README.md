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

## What it does / 做什麼
- A bare ESP32-C6 (no PIR, no camera in the product) senses human
  movement from Wi-Fi CSI disturbance between the board and router.
- ESPectre `high_accuracy` ML detector outputs a movement score and
  motion on/off to Home Assistant.
- `monitor/` logs CSI score together with camera zone diffs so the
  detector can be scored against ground truth and tuned until it is
  accurate standalone, with the camera removed.

- 一顆 ESP32-C6（產品不含 PIR、不含攝影機）從 Wi-Fi CSI 擾動
  感測人體移動。
- ESPectre `high_accuracy` 神經引擎輸出移動分數與 motion 開關
  到 Home Assistant。
- `monitor/` 同步記錄 CSI 分數與攝影機分區變化，用標準答案
  評分調參，調到拿掉攝影機也準為止。

## Requirements / 硬體與環境需求
- ESP32-C6 board (ESP-IDF framework), 2.4 GHz Wi-Fi, signal
  roughly -40 to -70 dBm, placed where people cross the
  board-to-router path.
- ESPHome 2026.10+ (ESPectre built in), Home Assistant.
- For validation only: any camera exposed in HA as a camera entity.

- ESP32-C6 開發板（ESP-IDF）、2.4 GHz Wi-Fi、訊號約
  -40 到 -70 dBm，放在人會穿越板子與路由器連線的位置。
- ESPHome 2026.10+（內建 ESPectre）、Home Assistant。
- 驗證用攝影機任一台，HA 有 camera entity 即可。

## Calibration summary / 校準摘要
1. Label scenarios with the camera: cat only / nobody, outdoor
   loitering, door entry, indoor walking.
2. Compare CSI score per label; indoor walking saturates
   (0.81-0.9999), outdoor loitering is weak (up to ~0.29
   statistical scale).
3. Tune ML threshold (probability scale, default 0.5) and
   on/off hits against labels; repeat over days.
4. Accept only when standalone accuracy (camera removed from the
   decision) meets your target. Full method: `docs/CALIBRATION.md`.

1. 用攝影機標記情境：只有貓/無人、門外徘徊、進門、門內走動。
2. 對照各標籤的 CSI 分數；門內飽和（0.81-0.9999），
   門外徘徊弱（統計尺度最高約 0.29）。
3. 用標籤調 ML 門檻（機率尺度，預設 0.5）與 on/off hits，
   連續數日重複。
4. 以「拿掉攝影機的獨立準確率」達標才算完成。
   完整方法見 `docs/CALIBRATION.md`。

## Limitations / 限制（實測）
- CSI senses movement, not presence or headcount; it cannot tell
  how many people, or person vs cat by itself.
- ML at default threshold 0.5 missed outdoor walking in our test
  (camera door-zone diff 2.06-2.70 while ML score stayed 0.0);
  threshold tuning against labels is required per location.
- Snapshot polling is ~8 s/sample; fast door crossings can be
  missed in validation logs.
- Environment-dependent: recalibrate after moving the board,
  router, or furniture.

- CSI 感測的是移動，不是存在或人數；分不出幾個人，
  也不能單獨分人與貓。
- ML 預設門檻 0.5 在我們實測漏掉門外走動（攝影機門外區
  2.06-2.70 時 ML score 為 0.0），必須依地點用標籤調門檻。
- 快照取樣約 8 秒一筆，快速跨門可能漏記。
- 環境相依：板子、路由器、家具移動後要重新校準。
