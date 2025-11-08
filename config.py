import os

PG_DSN = os.getenv("PG_DSN", "postgresql://hist:hist@localhost:5432/historian")

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "plant/+/tags/#")

OPC_ENDPOINT = os.getenv("OPC_ENDPOINT", "opc.tcp://localhost:4840")
PROMETHEUS_PORT = int(os.getenv("PROMETHEUS_PORT", "9108"))
