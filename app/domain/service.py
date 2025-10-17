# app/domain/service.py
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone
from .models import Task, TaskStatus
from .repository import TaskRepo
from ..core.mq import MQPublisher

class TaskService:
    def __init__(self, db: AsyncSession, mq: MQPublisher):
        self.db, self.repo, self.mq = db, TaskRepo(db), mq

    async def create_and_enqueue(self, title, description, priority):
        t = Task(title=title, description=description, priority=priority, status=TaskStatus.NEW)
        await self.repo.create(t)
        t.status = TaskStatus.PENDING
        await self.db.flush()
        await self.mq.publish_task(t.id, priority)
        await self.db.commit()
        return t

    async def cancel(self, task_id):
        task = await self.repo.get(task_id)
        if not task: return None
        if task.status in (TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED): return task
        await self.repo.set_cancel(task_id)
        await self.db.commit()
        return task
