import asyncio
from datetime import datetime, timezone

from opcua import Client
from prometheus_client import Counter

import db
import config

opcua_samples = Counter("opcua_samples_total", "opc ua samples ingested")

OPC_TAGS = [
    "ns=2;s=Demo.Static.Scalar.Double"
]

async def poll_loop():
    await db.init_pool()
    client = Client(config.OPC_ENDPOINT)
    client.connect()
    try:
        nodes = [client.get_node(n) for n in OPC_TAGS]
        while True:
            for node in nodes:
                v = node.get_value()
                ts = datetime.now(timezone.utc)
                await db.insert_sample(str(node), float(v), ts)
                opcua_samples.inc()
            await asyncio.sleep(2.0)
    finally:
        client.disconnect()

if __name__ == "__main__":
    asyncio.run(poll_loop())
