#!/usr/bin/env python3
"""Fuse ESP32-C6 CSI motion score with camera zone diffs.

The camera is a validation instrument only: it labels events
(outdoor walking / door entry / indoor person / quiet) so the
CSI detector can be calibrated and its standalone accuracy measured.
"""
import time, datetime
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
last_event = None
out = open(os.environ.get("EVENTS_FILE", "events.jsonl"), "a")
while True:
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    try:
        score = float(ha_get(f"/api/states/{SCORE_ENTITY}")["state"])
        motion = ha_get(f"/api/states/{MOTION_ENTITY}")["state"]
        img = Image.open(io.BytesIO(snapshot())).resize((960, 540))
        if prev:
            door = zone_diff(prev, img, DOOR_ZONE)
            indoor = zone_diff(prev, img, INDOOR_ZONE)
            event = classify(door, indoor)
            rec = {"time": ts, "event": event, "c6_score": round(score, 4),
                   "motion": motion, "door_diff": door, "indoor_diff": indoor}
            print(json.dumps(rec), flush=True)
            if event != last_event and event in ("outdoor_walking", "door_entry"):
                out.write(json.dumps(rec) + "\n"); out.flush()
            last_event = event
        prev = img
    except Exception as e:
        print(ts, "ERR", e, flush=True)
    time.sleep(1)
