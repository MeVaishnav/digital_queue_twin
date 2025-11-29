#!/usr/bin/env python3
import argparse, requests, time, uuid, random
from datetime import datetime, timezone
LOCATION_IDS = ["11111111-1111-1111-1111-111111111111"]
def gen_bucket(loc):
    now = datetime.now(timezone.utc).replace(second=0,microsecond=0)
    unique = max(0, int(random.gauss(5,3)))
    return {
        "location_id": loc,
        "bucket_ts": now.isoformat().replace('+00:00','Z'),
        "unique_devices": unique,
        "mean_rssi": -60 + random.random()*5,
        "accel_variance": random.random(),
        "sound_energy": random.random()*10,
        "door_counts": random.randint(0,2),
        "counters_open": 1
    }
def run(target, locations, interval):
    locs = LOCATION_IDS[:locations]
    while True:
        payload = [gen_bucket(l) for l in locs]
        try:
            r = requests.post(target, json=payload, timeout=5)
            print("POST", r.status_code, payload)
        except Exception as e:
            print("POST failed:", e)
        time.sleep(interval)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--target", default="http://localhost:8000/ingest/buckets")
    p.add_argument("--locations", type=int, default=1)
    p.add_argument("--interval", type=int, default=60)
    args=p.parse_args()
    run(args.target, args.locations, args.interval)
