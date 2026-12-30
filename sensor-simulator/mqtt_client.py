import json
import paho.mqtt.client as mqtt

from config import MQTT_BROKER, MQTT_PORT, MQTT_TOPIC


class MQTTClient:

    def __init__(self):
        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id="smart-factory-simulator"
        )

        self.client.on_connect = self.on_connect

    def on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code == 0:
            print("Sensor Simulator connected to MQTT Broker")
        else:
            print(f"MQTT connection failed: {reason_code}")

    def connect(self):
        self.client.connect(
            MQTT_BROKER,
            MQTT_PORT,
            keepalive=60
        )
        self.client.loop_start()

    def publish(self, reading):
        payload = json.dumps(reading)

        result = self.client.publish(
            MQTT_TOPIC,
            payload,
            qos=1
        )

        result.wait_for_publish()

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print(
                f"Published | Machine {reading['machine_id']} | "
                f"Power: {reading['power_kw']} kW"
            )
        else:
            print("MQTT publish failed")

    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()