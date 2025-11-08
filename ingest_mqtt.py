import json
from datetime import datetime, timezone
import asyncio

import paho.mqtt.client as mqtt
from prometheus_client import Counter

import db
import config

mqtt_samples = Counter("mqtt_samples_total", "mqtt samples ingested")

def on_connect(client, userdata, flags, rc):
    client.subscribe(config.MQTT_TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode("utf-8"))
        name = payload.get("tag") or msg.topic
        value = float(payload.get("value"))
        ts_str = payload.get("ts")
        ts = datetime.fromisoformat(ts_str) if ts_str else datetime.now(timezone.utc)
    except Exception:
        return

    asyncio.get_event_loop().create_task(db.insert_sample(name, value, ts))
    mqtt_samples.inc()

def run():
    loop = asyncio.get_event_loop()
    loop.run_until_complete(db.init_pool())

    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(config.MQTT_HOST, config.MQTT_PORT, 60)
    client.loop_forever()

if __name__ == "__main__":
    run()
