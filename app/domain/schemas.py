# app/domain/schemas.py
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from .models import TaskPriority, TaskStatus

class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    priority: TaskPriority = TaskPriority.MEDIUM

class TaskOut(BaseModel):
    id: UUID
    title: str
    description: str | None
    priority: TaskPriority
    status: TaskStatus
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    result: dict | None
    error: dict | None

class TaskList(BaseModel):
    items: list[TaskOut]
    total: int

class TaskStatusOut(BaseModel):
    id: UUID
    status: TaskStatus
    cancel_requested: bool
