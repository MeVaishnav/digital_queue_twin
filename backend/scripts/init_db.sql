CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE TABLE IF NOT EXISTS locations (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT,
    city TEXT,
    geo_point TEXT,
    metadata JSONB,
    avg_service_time_seconds INT DEFAULT 180,
    counters_open INT DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS agg_bucket (
    location_id UUID NOT NULL,
    bucket_ts TIMESTAMP WITH TIME ZONE NOT NULL,
    unique_devices INT NOT NULL,
    mean_rssi FLOAT,
    accel_var FLOAT,
    sound_energy FLOAT,
    door_counts INT,
    counters_open INT,
    PRIMARY KEY (location_id, bucket_ts)
);
SELECT create_hypertable('agg_bucket', 'bucket_ts', if_not_exists => TRUE);
CREATE TABLE IF NOT EXISTS virtual_holds (
    id UUID PRIMARY KEY,
    location_id UUID NOT NULL,
    ticket_number INT NOT NULL,
    user_id TEXT,
    created_ts TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    estimated_come_ts TIMESTAMP WITH TIME ZONE,
    status TEXT NOT NULL
);
INSERT INTO locations (id, name, type, city, geo_point, metadata)
VALUES ('11111111-1111-1111-1111-111111111111','Main Branch','Bank','City','0,0','{}')
ON CONFLICT (id) DO NOTHING;
