import random
import time
import requests
from datetime import datetime, timezone

from config import API_URL, MACHINES, SIMULATION_INTERVAL


def generate_reading(machine):
    voltage = round(random.uniform(210, 240), 2)
    current = round(random.uniform(20, 75), 2)

    power = round((voltage * current) / 1000, 2)

    return {
        "machine_id": machine["machine_id"],
        "voltage": voltage,
        "current": current,
        "power_kw": power,
        "energy_kwh": power * (SIMULATION_INTERVAL / 3600),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def send_reading(reading):
    try:
        response = requests.post(
            f"{API_URL}/energy/ingest",
            json=reading,
            timeout=10
        )

        response.raise_for_status()

        print(
            f"Machine {reading['machine_id']} | "
            f"Power: {reading['power_kw']} kW | "
            f"Status: Sent successfully"
        )

    except requests.RequestException as error:
        print(f"Failed to send reading: {error}")


def start_simulator():
    print("Smart Factory Sensor Simulator Started")

    while True:
        for machine in MACHINES:
            reading = generate_reading(machine)
            send_reading(reading)

        time.sleep(SIMULATION_INTERVAL)


if __name__ == "__main__":
    start_simulator()