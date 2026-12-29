# Calibration method / 校準方法

## Idea / 概念
The camera is a temporary validation instrument, not part of the product.
Camera zone diffs label ground-truth events; the ESP32-C6 CSI detector
(ESPectre `high_accuracy`, an ML neural-network detector) is calibrated
and scored against those labels. The goal is standalone CSI accuracy
with no camera installed.

攝影機只是暫時的驗證工具，不是產品的一部分。用攝影機分區變化量標記
標準答案事件，校準 ESP32-C6 CSI 偵測器（ESPectre `high_accuracy`，
ML 神經網路偵測器），並以「無攝影機獨立準確率」為評估標準。

## Measured baselines / 實測基準
| Scenario 情境 | C6 score | Door zone 門外區 | Indoor zone 室內區 | Motion |
|---|---|---|---|---|
| Cat only 只有貓 | 0.0002-0.0172 | 1.05-1.14 | 0.57-0.58 | off |
| Outdoor loitering 門外徘徊 | 0.0063 / 0.0081 / 0.2868 | 2.43-2.80 | 0.58-0.95 | varies |
| Door entry 進門瞬間 | - | 14.87 | 1.53 | on |
| Indoor walking 門內走動 | 0.81-0.9999 (saturated) | up to 27.13 | 14.44-35.94 | on |

Key finding: CSI intensity saturates indoors and overlaps the outdoor
range, so CSI alone cannot tell indoor from outdoor. That is exactly
what the camera labels are used to quantify, and what the ML detector
is evaluated on.

關鍵發現：CSI 強度在室內飽和、與門外範圍重疊，單靠強度分不出
門內外。這正是攝影機標籤要量化的事，也是 ML 偵測器的評估重點。

## Rules used for labeling / 標記規則
- `outdoor_walking`: door diff 2.0-5 and indoor diff < 1.2
- `door_entry`: door diff >= 5
- `indoor_person`: indoor diff >= 10 (takes priority)
- `quiet`: both zones near baseline (cat only / nobody)

## Detector settings / 偵測器設定
- `lightweight` (statistical): manual threshold 0.05, on_hits 2, off_hits 20.
  Auto calibration at boot needs an empty, still room for ~10 s.
- `high_accuracy` (ML neural network): threshold is a probability
  scale, default 0.5. No boot calibration needed.
- Switching profile at runtime works via the HA select entity;
  set `detection_algorithm: high_accuracy` in YAML to make ML the
  boot default.

## Procedure / 流程
1. Flash the ESPHome config, confirm entities in Home Assistant.
2. Tune `DOOR_ZONE` / `INDOOR_ZONE` to your camera view.
3. Run `collect.py` during labeled scenarios (cat only, outdoor
   loitering, entry, indoor walking).
4. Run `monitor.py` under `run-monitor.sh` for continuous logging.
5. Score the CSI detector against camera labels; adjust threshold
   and hits; repeat until standalone accuracy is acceptable.

## Limits / 限制
- Snapshot polling is ~8 s per sample; fast door crossings can be missed.
- CSI senses motion disturbing the board-to-router path, not presence.
- Results are environment-dependent; recalibrate per location.
