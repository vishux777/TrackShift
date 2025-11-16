import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta


# -------------------------------------------------------------
# HELPER FUNCTIONS
# -------------------------------------------------------------

def realistic_engine_vibration(rpm, speed, throttle, brake):
    base = (rpm / 9000) * 0.8
    throttle_factor = throttle * 0.6
    brake_factor = brake * 0.4
    speed_factor = 0.15 * (1 - (speed / 350))
    noise = random.uniform(0.02, 0.12)
    return round(max(base + throttle_factor + speed_factor + noise - brake_factor, 0), 3)


def random_weather():
    return random.choice([
        "Sunny", "Partly Cloudy", "Variably cloudy",
        "Overcast", "Light Rain", "Heavy Rain"
    ])


def realistic_gear(speed):
    if speed < 60: return 1
    if speed < 110: return 2
    if speed < 150: return 3
    if speed < 190: return 4
    if speed < 230: return 5
    if speed < 280: return 6
    if speed < 320: return 7
    return 8


def generate_lap_times(num_laps=40):
    base = 96.0  # avg ~1:36
    laps = [base + random.uniform(-3, 3) for _ in range(num_laps)]
    return laps, min(laps)


# -------------------------------------------------------------
# WIND SPEED LOGIC (NEW, REALISTIC)
# -------------------------------------------------------------
def dynamic_wind_speed(base_wind, track_position):
    """
    Track-position based wind variation:
    - On straights: wind increases (+1 to +4)
    - Corners: turbulent wind (-2 to +2)
    - Random small gusts throughout
    """
    # large sectors = 3 straight segments + 3 corners
    if 0.00 <= track_position < 0.15:       # main straight
        sector_effect = random.uniform(1, 4)
    elif 0.15 <= track_position < 0.32:     # corner sector
        sector_effect = random.uniform(-1, 2)
    elif 0.32 <= track_position < 0.48:     # mid straight
        sector_effect = random.uniform(0.5, 3)
    elif 0.48 <= track_position < 0.62:     # technical corners
        sector_effect = random.uniform(-2, 1)
    elif 0.62 <= track_position < 0.80:     # long straight
        sector_effect = random.uniform(1, 5)
    else:
        sector_effect = random.uniform(-1, 3)

    # random gusts
    gust = random.uniform(-1.0, 1.5)

    wind_speed = base_wind + sector_effect + gust
    return max(1.0, round(wind_speed, 1))  # never zero


# -------------------------------------------------------------
# MAIN GENERATOR
# -------------------------------------------------------------

def generate_full_telemetry(n_rows=120000):
    laps, best_lap = generate_lap_times(80)
    last_lap = laps[-1]

    weather_condition = random_weather()
    base_weather_temp = random.randint(18, 32)
    base_wind = random.randint(5, 18)    # base wind

    session_start = datetime.utcnow()
    rows = []

    for i in range(n_rows):

        now = session_start + timedelta(milliseconds=i * 50)

        rpm = random.randint(1800, 9000)
        speed = random.uniform(40, 350)
        throttle = random.uniform(0.0, 1.0)
        brake = random.uniform(0.0, 1.0)
        gear = realistic_gear(speed)

        vibration = realistic_engine_vibration(rpm, speed, throttle, brake)

        tireTemps = [
            random.uniform(78, 108),
            random.uniform(78, 108),
            random.uniform(82, 112),
            random.uniform(82, 112),
        ]

        track_position = (i % 1200) / 1200
        current_lap_time = (i % 1200) * 0.05
        delta = round(current_lap_time - best_lap, 3)

        fuel = max(0, 100 - (i * 0.0009))  # slower burn, lasts long race

        wind_speed = dynamic_wind_speed(base_wind, track_position)

        rows.append({
            "Date": now.strftime("%Y-%m-%d"),
            "SessionTime": now.strftime("%H:%M:%S"),
            "Time": now.strftime("%H:%M:%S.%f")[:-3],

            "RPM": rpm,
            "Speed": round(speed, 2),
            "nGear": gear,
            "Throttle": round(throttle, 3),
            "Brake": round(brake, 3),
            "Status": "OK",
            "Driver": "DriverA",

            "EngineVibration": vibration,

            # WEATHER (updated)
            "WeatherCondition": weather_condition,
            "WeatherTemp": f"{base_weather_temp}°C",
            "WeatherWind": f"{wind_speed} mph",

            # TRACK MAP
            "TrackPosition": round(track_position, 4),
            "TrackName": "Nürburgring",
            "TrackLocation": "Germany",

            # LAP TIMER
            "CurrentLap": round(current_lap_time, 3),
            "LapDelta": delta,
            "BestLap": best_lap,
            "LastLap": last_lap,

            # TIRES + FUEL
            "TireFL": round(tireTemps[0], 1),
            "TireFR": round(tireTemps[1], 1),
            "TireRL": round(tireTemps[2], 1),
            "TireRR": round(tireTemps[3], 1),
            "Fuel": round(fuel, 4)
        })

    return pd.DataFrame(rows)


# -------------------------------------------------------------
# EXPORT DATASET (120k+ ROWS)
# -------------------------------------------------------------
df = generate_full_telemetry(120000)
df.to_csv("telemetry_full_dataset_large.csv", index=False)

print("Generated telemetry_full_dataset_large.csv with 120,000+ rows.")
