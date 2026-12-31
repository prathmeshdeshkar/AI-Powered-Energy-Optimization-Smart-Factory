
import json
import paho.mqtt.client as mqtt

from datetime import datetime, timezone

from database import SessionLocal
from models import (
    Machine,
    EnergyReading,
    MachineSensorReading,
)


MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "smartfactory/energy"


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT Broker")
        client.subscribe(MQTT_TOPIC)
        print(f"Subscribed to: {MQTT_TOPIC}")
    else:
        print(f"MQTT connection failed: {reason_code}")


def on_message(client, userdata, message):
    db = SessionLocal()

    try:
        payload = json.loads(message.payload.decode("utf-8"))

        machine = db.query(Machine).filter(
            Machine.id == payload["machine_id"]
        ).first()

        if not machine:
            print(f"Machine {payload['machine_id']} not found")
            return

        timestamp = datetime.fromisoformat(
            payload["timestamp"].replace("Z", "+00:00")
        )

        if timestamp.tzinfo is not None:
            timestamp = timestamp.astimezone(
                timezone.utc
            ).replace(tzinfo=None)

        # Save energy reading
        energy_reading = EnergyReading(
            machine_id=payload["machine_id"],
            voltage=payload["voltage"],
            current=payload["current"],
            power_kw=payload["power_kw"],
            energy_kwh=payload["energy_kwh"],
            timestamp=timestamp
        )

        # Save predictive maintenance sensor reading
        sensor_reading = MachineSensorReading(
            machine_id=payload["machine_id"],
            machine_type=payload["machine_type"],
            air_temperature=payload["air_temperature"],
            process_temperature=payload["process_temperature"],
            rotational_speed=payload["rotational_speed"],
            torque=payload["torque"],
            tool_wear=payload["tool_wear"],
            timestamp=timestamp
        )

        db.add(energy_reading)
        db.add(sensor_reading)

        db.commit()

        print(
            f"MQTT readings saved | "
            f"Machine: {machine.id} | "
            f"Power: {energy_reading.power_kw} kW | "
            f"Speed: {sensor_reading.rotational_speed} RPM | "
            f"Torque: {sensor_reading.torque} Nm"
        )

    except Exception as error:
        db.rollback()
        print(f"MQTT message processing error: {error}")

    finally:
        db.close()


def start_mqtt_subscriber():
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="smart-factory-backend"
    )

    client.on_connect = on_connect
    client.on_message = on_message

    client.reconnect_delay_set(
        min_delay=1,
        max_delay=30
    )

    client.connect_async(
        MQTT_BROKER,
        MQTT_PORT,
        keepalive=60
    )

    client.loop_start()

    return client
