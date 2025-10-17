# app/api/deps.py
from ..core.db import SessionLocal
from ..core.mq import MQPublisher
pub = MQPublisher()
async def get_db():
    async with SessionLocal() as s: yield s
async def get_publisher(): yield pub