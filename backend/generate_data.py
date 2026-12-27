
import requests
import time
import random
from datetime import datetime, timedelta

API_URL = "http://127.0.0.1:8000/energy/ingest"

TOTAL_REQUESTS = 100
MACHINE_ID = 1

def get_machine_load(hour):
    if 6 <= hour < 14:
        return random.uniform(0.60, 0.90)
    elif 14 <= hour < 22:
        return random.uniform(0.70, 1.00)
    else:
        return random.uniform(0.15, 0.40)


# Simulate a full working day in 5-minute intervals
start_time = datetime(2026, 12, 1, 6, 0)

for i in range(TOTAL_REQUESTS):
    try:
        simulated_time = start_time + timedelta(minutes=i * 5)

        hour = simulated_time.hour
        load_factor = get_machine_load(hour)

        base_power = 20
        power = round(base_power * load_factor, 2)

        voltage = round(random.uniform(225, 235), 2)
        current = round((power * 1000) / voltage, 2)

        energy = round(power * (5 / 60), 3)

        payload = {
            "machine_id": MACHINE_ID,
            "voltage": voltage,
            "current": current,
            "power_kw": power,
            "energy_kwh": energy,
            "timestamp": simulated_time.isoformat()
        }

        response = requests.post(
            API_URL,
            json=payload,
            timeout=10
        )

        response.raise_for_status()

        print(
            f"Reading {i + 1}/{TOTAL_REQUESTS} saved | "
            f"Time: {simulated_time} | "
            f"Power: {power} kW"
        )

    except requests.RequestException as error:
        print(f"Error: {error}")
        break

    time.sleep(0.2)

print("Energy data generation completed!")
