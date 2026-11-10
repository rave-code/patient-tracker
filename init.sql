CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS vitals (
    time        TIMESTAMPTZ NOT NULL,
    patient_id  TEXT        NOT NULL,
    hr          INTEGER,
    spo2        NUMERIC(4,1),
    temp        NUMERIC(4,1)
);
SELECT create_hypertable('vitals', 'time', if_not_exists => TRUE);

CREATE TABLE IF NOT EXISTS alerts (
    time        TIMESTAMPTZ NOT NULL DEFAULT now(),
    patient_id  TEXT,
    level       TEXT,
    message     TEXT
);
CREATE INDEX IF NOT EXISTS idx_vitals_patient_time
  ON vitals (patient_id, time DESC);