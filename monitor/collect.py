#!/usr/bin/env python3
"""Collect synchronized CSI score + camera zone samples for calibration."""
import time, datetime, sys
import os, urllib.request, json, io, statistics
from PIL import Image

HA_URL = os.environ.get("HA_URL", "http://homeassistant.local:8123").rstrip("/")
HA_TOKEN = os.environ.get("HA_TOKEN", "")
CAMERA_ENTITY = os.environ.get("CAMERA_ENTITY", "camera.front_door")
SCORE_ENTITY = os.environ.get("SCORE_ENTITY", "sensor.c6_wifi_motion_movement_score")
MOTION_ENTITY = os.environ.get("MOTION_ENTITY", "binary_sensor.c6_wifi_motion_motion")
# Zone boxes on a 960x540 frame: tune to your camera view.
DOOR_ZONE = tuple(int(x) for x in os.environ.get("DOOR_ZONE", "190,150,360,360").split(","))
INDOOR_ZONE = tuple(int(x) for x in os.environ.get("INDOOR_ZONE", "250,300,750,540").split(","))

def ha_get(path):
    req = urllib.request.Request(HA_URL + path, headers={"Authorization": "Bearer " + HA_TOKEN})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())

def snapshot():
    req = urllib.request.Request(f"{HA_URL}/api/camera_proxy/{CAMERA_ENTITY}",
                                 headers={"Authorization": "Bearer " + HA_TOKEN})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()

def zone_diff(a, b, box):
    A = a.crop(box).convert("L").resize((80, 80))
    B = b.crop(box).convert("L").resize((80, 80))
    return round(statistics.mean(abs(x - y) for x, y in zip(A.getdata(), B.getdata())), 2)

def classify(door, indoor):
    if indoor >= 10:
        return "indoor_person"
    if door >= 5:
        return "door_entry"
    if door >= 2.0 and indoor < 1.2:
        return "outdoor_walking"
    return "quiet"

prev = None
out = open(os.environ.get("SAMPLES_FILE", "samples.jsonl"), "a")
count = int(sys.argv[1]) if len(sys.argv) > 1 else 18
for _ in range(count):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    try:
        score = float(ha_get(f"/api/states/{SCORE_ENTITY}")["state"])
        motion = ha_get(f"/api/states/{MOTION_ENTITY}")["state"]
        img = Image.open(io.BytesIO(snapshot())).resize((960, 540))
        if prev:
            door = zone_diff(prev, img, DOOR_ZONE)
            indoor = zone_diff(prev, img, INDOOR_ZONE)
        else:
            door = indoor = None
        prev = img
        rec = {"time": ts, "c6_score": round(score, 4), "motion": motion,
               "door_zone_diff": door, "indoor_zone_diff": indoor}
        print(json.dumps(rec), flush=True)
        out.write(json.dumps(rec) + "\n"); out.flush()
    except Exception as e:
        print(ts, "ERR", e, flush=True)
    time.sleep(8)
