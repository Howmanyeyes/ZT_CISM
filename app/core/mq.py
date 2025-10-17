# app/core/mq.py
import json, os
from aio_pika import connect_robust, Message, DeliveryMode, ExchangeType

RABBIT_URL = os.getenv("RABBIT_URL", "amqp://guest:guest@rabbitmq/")

QUEUE = "tasks"
DLX   = "tasks.dlx"

class MQPublisher:
    def __init__(self): self._conn = None; self._ch = None

    async def init(self):
        self._conn = await connect_robust(RABBIT_URL)
        self._ch = await self._conn.channel(publisher_confirms=True)
        args = {
          "x-max-priority": 10,
          "x-dead-letter-exchange": DLX,
        }
        await self._ch.declare_queue(QUEUE, durable=True, arguments=args)
        await self._ch.declare_exchange(DLX, ExchangeType.FANOUT, durable=True)
    async def publish_task(self, task_id, priority):
        prio = {"LOW":1, "MEDIUM":5, "HIGH":9}[str(priority)]
        msg = Message(json.dumps({"task_id": str(task_id)}).encode(),
                      delivery_mode=DeliveryMode.PERSISTENT,
                      priority=prio)
        await self._ch.default_exchange.publish(msg, routing_key=QUEUE)
