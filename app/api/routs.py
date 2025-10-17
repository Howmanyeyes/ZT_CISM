# app/api/routes.py
from fastapi import APIRouter, Depends, HTTPException, Query
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.schemas import TaskCreate, TaskOut, TaskList, TaskStatusOut
from ..domain.models import TaskStatus, TaskPriority, Task
from ..domain.service import TaskService
from .deps import get_db, get_publisher

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])

@router.post("", response_model=TaskOut, status_code=201)
async def create_task(body: TaskCreate,
                      db: AsyncSession = Depends(get_db),
                      pub=Depends(get_publisher)):
    s = TaskService(db, pub)
    t = await s.create_and_enqueue(body.title, body.description, body.priority)
    return t

@router.get("", response_model=TaskList)
async def list_tasks(status: TaskStatus | None = Query(None),
                     priority: TaskPriority | None = Query(None),
                     limit: int = 50, offset: int = 0,
                     db: AsyncSession = Depends(get_db)):
    from ..domain.repository import TaskRepo
    repo = TaskRepo(db)
    items, total = await repo.page(status, priority, limit, offset)
    return {"items": items, "total": total}

@router.get("/{task_id}", response_model=TaskOut)
async def get_task(task_id: UUID, db: AsyncSession = Depends(get_db)):
    t = await db.get(Task, task_id)
    if not t: raise HTTPException(404, "Not found")
    return t

@router.get("/{task_id}/status", response_model=TaskStatusOut)
async def status_task(task_id: UUID, db: AsyncSession = Depends(get_db)):
    t = await db.get(Task, task_id)
    if not t: raise HTTPException(404, "Not found")
    return {"id": t.id, "status": t.status, "cancel_requested": t.cancel_requested}

@router.delete("/{task_id}", status_code=202)
async def cancel_task(task_id: UUID,
                      db: AsyncSession = Depends(get_db),
                      pub=Depends(get_publisher)):
    s = TaskService(db, pub)
    t = await s.cancel(task_id)
    if not t: raise HTTPException(404, "Not found")
    return {"ok": True}
