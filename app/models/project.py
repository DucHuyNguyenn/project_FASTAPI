"""
project.py
-----------
Model Project - đại diện bảng `projects`.

Quan hệ 2 chiều:
- Project N---1 User        (owner)     -> user.owned_projects
- Project 1---N ProjectMember (members) -> project_member.project
- Project 1---N Task        (tasks)     -> task.project
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean, text

from sqlalchemy.orm import relationship,Mapped,mapped_column

from models.base import Base


class Project(Base):
    __tablename__ = "projects"

    id:Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name:Mapped[str] = mapped_column(String(255), nullable=False)
    description:Mapped[str] = mapped_column(Text, nullable=True)
    owner_id:Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    created_at:Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now())

    # Nâng cao: soft delete (bật khi cần dùng)
    is_deleted:Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at:Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # --- Quan hệ 2 chiều ---

    # Chủ sở hữu project
    # ngược lại: User.owned_projects (xem user.py)
    owner = relationship(
        "User",
        back_populates="owned_projects",
    )

    # Danh sách thành viên (qua bảng trung gian project_members)
    # ngược lại: ProjectMember.project (xem project_member.py)
    members = relationship(
        "ProjectMember",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    # Danh sách task thuộc project
    # ngược lại: Task.project (xem task.py)
    tasks = relationship(
        "Task",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    