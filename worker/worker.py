# worker/worker.py
import asyncio, json, os, signal
from aio_pika import connect_robust
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from datetime import datetime, timezone
from app.domain.models import Task, TaskStatus

RABBIT_URL = os.getenv("RABBIT_URL", "amqp://guest:guest@rabbitmq/")
QUEUE = "tasks"

DB_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:pass@db:5432/tasks")
engine = create_async_engine(DB_URL, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

CONCURRENCY = int(os.getenv("WORKER_CONCURRENCY", "8"))

async def execute_task_logic(task: Task) -> dict:
    # имитация полезной работы
    await asyncio.sleep(1.0)
    return {"echo": task.title}

async def handle_message(message):
    async with message.process(requeue=False):
        payload = json.loads(message.body.decode())
        task_id = payload["task_id"]
        async with SessionLocal() as s:
            t: Task | None = await s.get(Task, task_id, with_for_update="read")
            if not t or t.status not in (TaskStatus.PENDING, TaskStatus.IN_PROGRESS):
                return
            if t.cancel_requested:
                t.status = TaskStatus.CANCELLED; t.finished_at = datetime.now(timezone.utc)
                await s.commit(); return

            t.status = TaskStatus.IN_PROGRESS; t.started_at = t.started_at or datetime.now(timezone.utc)
            t.version += 1
            await s.flush()
            try:
                result = await execute_task_logic(t)
                if t.cancel_requested:
                    t.status = TaskStatus.CANCELLED
                else:
                    t.status = TaskStatus.COMPLETED
                    t.result = result
                t.finished_at = datetime.now(timezone.utc)
                await s.commit()
            except Exception as e:
                t.status = TaskStatus.FAILED
                t.error = {"type": type(e).__name__, "msg": str(e)}
                t.finished_at = datetime.now(timezone.utc)
                await s.commit()
                # выбросим в DLQ через nack(requeue=False) — но мы уже ack'нули via process.
                # Если нужен DLQ, не используйте context manager, делайте explicit nack.
                # Здесь считаем задачу обработанной.

async def main():
    conn = await connect_robust(RABBIT_URL)
    ch = await conn.channel()
    await ch.set_qos(prefetch_count=CONCURRENCY)
    q = await ch.declare_queue(QUEUE, durable=True)
    await q.consume(handle_message)
    stop = asyncio.Future()
    for sig in (signal.SIGINT, signal.SIGTERM):
        asyncio.get_running_loop().add_signal_handler(sig, stop.set_result, None)
    await stop

if __name__ == "__main__":
    asyncio.run(main())
