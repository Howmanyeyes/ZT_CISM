# app/domain/repository.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, and_
from .models import Task, TaskStatus

class TaskRepo:
    def __init__(self, session: AsyncSession): self.s = session

    async def create(self, obj: Task) -> Task:
        self.s.add(obj); await self.s.flush(); return obj

    async def get(self, task_id):
        return await self.s.get(Task, task_id)

    async def page(self, status=None, priority=None, limit=50, offset=0):
        stmt = select(Task)
        if status: stmt = stmt.where(Task.status == status)
        if priority: stmt = stmt.where(Task.priority == priority)
        total = await self.s.scalar(select(func.count()).select_from(stmt.subquery()))
        items = (await self.s.scalars(stmt.order_by(Task.created_at.desc()).limit(limit).offset(offset))).all()
        return items, total

    async def set_cancel(self, task_id):
        await self.s.execute(update(Task).where(Task.id==task_id).values(cancel_requested=True))
