# backend/app/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os, datetime
import psycopg2
from dotenv import load_dotenv
load_dotenv()

DB_DSN = os.getenv("DATABASE_URL")
app = FastAPI(title="Digital Queue Twin - Minimal API")

class Bucket(BaseModel):
    location_id: str
    bucket_ts: datetime.datetime
    unique_devices: int
    mean_rssi: float = None
    accel_variance: float = None
    sound_energy: float = None
    door_counts: int = None
    counters_open: int = 1

@app.post("/ingest/buckets")
def ingest_buckets(buckets: list[Bucket]):
    rows = [(b.location_id, b.bucket_ts.isoformat(), b.unique_devices, b.mean_rssi, b.accel_variance, b.sound_energy, b.door_counts, b.counters_open) for b in buckets]
    insert_sql = """
    INSERT INTO agg_bucket(location_id,bucket_ts,unique_devices,mean_rssi,accel_var,sound_energy,door_counts,counters_open)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT (location_id, bucket_ts) DO UPDATE SET unique_devices = EXCLUDED.unique_devices;
    """
    try:
        conn = psycopg2.connect(DB_DSN)
        cur = conn.cursor()
        for r in rows:
            cur.execute(insert_sql, r)
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"inserted": len(rows)}

@app.get("/locations/{location_id}/now")
def nowcast(location_id: str):
    try:
        conn = psycopg2.connect(DB_DSN)
        cur = conn.cursor()
        cur.execute("SELECT unique_devices, bucket_ts FROM agg_bucket WHERE location_id=%s ORDER BY bucket_ts DESC LIMIT 1", (location_id,))
        row = cur.fetchone()
        cur.close(); conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    if not row:
        raise HTTPException(status_code=404, detail="no data")
    queue_length = row[0]
    avg_service_seconds = int(os.getenv("AVG_SERVICE_TIME_SECONDS", "180"))
    wait_seconds = queue_length * avg_service_seconds
    return {"location_id": location_id, "queue_length": queue_length, "estimated_wait_seconds": wait_seconds, "model_version": "heuristic"}
