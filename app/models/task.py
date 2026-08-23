"""
task.py
--------
Model Task - đại diện bảng `tasks`.

Quan hệ 2 chiều:
- Task N---1 Project   (project)   -> project.tasks
- Task N---1 User      (assignee)  -> user.assigned_tasks  (nullable, có thể chưa giao ai)
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import  String, Text, DateTime, ForeignKey, Enum

from sqlalchemy.orm import relationship,Mapped,mapped_column

from models.base import Base


class TaskStatus(str, enum.Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class TaskPriority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Task(Base):
    __tablename__ = "tasks"

    id:Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id:Mapped[str] = mapped_column(String(36), ForeignKey("projects.id"), nullable=False)
    title:Mapped[str] = mapped_column(String(255), nullable=False)
    description:Mapped[str] = mapped_column(Text, nullable=True)
    assignee_id:Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    status:Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), nullable=False, default=TaskStatus.TODO)
    priority:Mapped[TaskPriority] = mapped_column(Enum(TaskPriority), nullable=False, default=TaskPriority.MEDIUM)
    due_date:Mapped[datetime] = mapped_column(DateTime, nullable=True)
    created_at:Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now())

    # --- Quan hệ 2 chiều ---

    # Project chứa task này
    # ngược lại: Project.tasks (xem project.py)
    project = relationship(
        "Project",
        back_populates="tasks",
    )

    # Người được giao task (có thể None nếu chưa assign)
    # ngược lại: User.assigned_tasks (xem user.py)
    assignee = relationship(
        "User",
        back_populates="assigned_tasks",
    )
