
import random
import time

from datetime import datetime, timezone

from config import MACHINES, SIMULATION_INTERVAL
from mqtt_client import MQTTClient


def generate_reading(machine):
    # Existing energy sensor readings
    voltage = round(random.uniform(210, 240), 2)
    current = round(random.uniform(20, 75), 2)

    power = round((voltage * current) / 1000, 2)

    # Predictive maintenance sensor readings
    air_temperature = round(random.uniform(295, 305), 2)

    process_temperature = round(
        air_temperature + random.uniform(8, 12), 2
    )

    rotational_speed = random.randint(1200, 1800)
    torque = round(random.uniform(25, 65), 2)
    tool_wear = random.randint(0, 250)

    return {
        "machine_id": machine["machine_id"],

        # Energy monitoring
        "voltage": voltage,
        "current": current,
        "power_kw": power,
        "energy_kwh": round(
            power * (SIMULATION_INTERVAL / 3600), 6
        ),

        # Predictive maintenance
        "machine_type": random.choice(["L", "M", "H"]),
        "air_temperature": air_temperature,
        "process_temperature": process_temperature,
        "rotational_speed": rotational_speed,
        "torque": torque,
        "tool_wear": tool_wear,

        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def start_simulator():
    mqtt_client = MQTTClient()
    mqtt_client.connect()

    print("Smart Factory MQTT Simulator Started")

    try:
        while True:
            for machine in MACHINES:
                reading = generate_reading(machine)
                mqtt_client.publish(reading)

            time.sleep(SIMULATION_INTERVAL)

    except KeyboardInterrupt:
        print("\nStopping sensor simulator...")

    finally:
        mqtt_client.disconnect()


if __name__ == "__main__":
    start_simulator()
