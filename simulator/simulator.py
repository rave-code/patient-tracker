import os
import time
import random
import psycopg2

PROFILES = {
    "Adult":   {"hr": 72, "spo2": 97, "temp": 36.8},
    "Child":   {"hr": 95, "spo2": 98, "temp": 36.9},
    "Elderly": {"hr": 68, "spo2": 95, "temp": 36.5},
    "Athlete": {"hr": 52, "spo2": 98, "temp": 36.6},
}


SCENARIOS = {
    "fever": {"hr": 0.15, "spo2": -0.01, "temp": 0.03, "seconds": 90},
    "apnea": {"hr": 0.30, "spo2": -0.25, "temp": 0.0,  "seconds": 40},
    "panic": {"hr": 2.00, "spo2": -0.02, "temp": 0.0,  "seconds": 30},
}
SCENARIO_CHANCE = 0.004  
COOLDOWN = 60           

state = {
    name: {**{k: float(v) for k, v in base.items()}, "scenario": None, "left": 0}
    for name, base in PROFILES.items()
}
last_alert = {}


def connect():
    while True:
        try:
            return psycopg2.connect(
                host=os.getenv("DB_HOST", "db"),
                dbname=os.getenv("DB_NAME", "health"),
                user=os.getenv("DB_USER", "tracker"),
                password=os.getenv("DB_PASSWORD", "tracker123"),
            )
        except psycopg2.OperationalError:
            print("Waiting for the database...")
            time.sleep(3)


def next_reading(name):
    s, base = state[name], PROFILES[name]
    if s["scenario"] is None and random.random() < SCENARIO_CHANCE:
        s["scenario"] = random.choice(list(SCENARIOS))
        s["left"] = SCENARIOS[s["scenario"]]["seconds"]
        print(f"[{name}] scenario started: {s['scenario']}")
    if s["scenario"]:
        sc = SCENARIOS[s["scenario"]]
        for k in ("hr", "spo2", "temp"):
            s[k] += sc[k]
        s["left"] -= 1
        if s["left"] <= 0:
            s["scenario"] = None
    else:
        for k in ("hr", "spo2", "temp"):
            s[k] += (base[k] - s[k]) * 0.05 
    hr = round(min(max(s["hr"] + random.uniform(-1, 1), 30), 200))
    spo2 = round(min(max(s["spo2"] + random.uniform(-0.2, 0.2), 70), 100), 1)
    temp = round(min(max(s["temp"] + random.uniform(-0.03, 0.03), 34), 42), 1)
    return hr, spo2, temp


def check(hr, spo2, temp):
    alerts = []
    if spo2 < 92:
        alerts.append(("CRITICAL", f"SpO2 very low: {spo2}%"))
    elif spo2 < 94:
        alerts.append(("WARNING", f"SpO2 low: {spo2}%"))
    if hr > 140 or hr < 40:
        alerts.append(("CRITICAL", f"Heart rate critical: {hr} bpm"))
    elif hr > 120 or hr < 50:
        alerts.append(("WARNING", f"Heart rate abnormal: {hr} bpm"))
    if temp > 39:
        alerts.append(("CRITICAL", f"High fever: {temp} C"))
    elif temp > 38:
        alerts.append(("WARNING", f"Fever: {temp} C"))
    return alerts


conn = connect()
conn.autocommit = True
cur = conn.cursor()
print("Simulator running.")

while True:
    for name in PROFILES:
        hr, spo2, temp = next_reading(name)
        cur.execute(
            "INSERT INTO vitals (time, patient_id, hr, spo2, temp) "
            "VALUES (now(), %s, %s, %s, %s)",
            (name, hr, spo2, temp),
        )
        for level, msg in check(hr, spo2, temp):
            key = (name, level)
            if time.time() - last_alert.get(key, 0) > COOLDOWN:
                cur.execute(
                    "INSERT INTO alerts (patient_id, level, message) VALUES (%s, %s, %s)",
                    (name, level, msg),
                )
                last_alert[key] = time.time()
                print(f"[{name}] {level}: {msg}")
    time.sleep(1)