# app/domain/models.py
import uuid, enum
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import TIMESTAMP, text, JSON, Enum, Boolean, Integer

class Base(DeclarativeBase): pass

class TaskPriority(str, enum.Enum):
    LOW="LOW"; MEDIUM="MEDIUM"; HIGH="HIGH"

class TaskStatus(str, enum.Enum):
    NEW="NEW"; PENDING="PENDING"; IN_PROGRESS="IN_PROGRESS"
    COMPLETED="COMPLETED"; FAILED="FAILED"; CANCELLED="CANCELLED"

class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str]
    description: Mapped[str | None]
    priority: Mapped[TaskPriority] = mapped_column(Enum(TaskPriority, name="task_priority"), default=TaskPriority.MEDIUM)
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus, name="task_status"), default=TaskStatus.NEW)
    created_at: Mapped[str] = mapped_column(TIMESTAMP(timezone=True), server_default=text("now()"))
    started_at: Mapped[str | None] = mapped_column(TIMESTAMP(timezone=True))
    finished_at: Mapped[str | None] = mapped_column(TIMESTAMP(timezone=True))
    result: Mapped[dict | None] = mapped_column(JSON)
    error: Mapped[dict | None]  = mapped_column(JSON)
    version: Mapped[int] = mapped_column(Integer, default=0)
    cancel_requested: Mapped[bool] = mapped_column(Boolean, default=False)
