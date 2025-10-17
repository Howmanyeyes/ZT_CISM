import asyncio
from app.domain.models import Task, TaskStatus
from worker.worker import execute_task_logic

async def test_logic():
    t = Task(title="x")  # не сохраняем, проверяем чистую функцию
    res = await execute_task_logic(t)
    assert "echo" in res
