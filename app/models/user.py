"""
user.py
--------
Model User - đại diện bảng `users`.

Quan hệ 2 chiều:
- User 1---N Project      (owned_projects)   -> project.owner_id
- User N---N Project       (qua project_members, memberships)
- User 1---N Task          (assigned_tasks)   -> task.assignee_id

Lưu ý: dùng string ("Project", "Task", ...) trong relationship() thay vì
import trực tiếp class, để tránh circular import giữa các file model.
SQLAlchemy chỉ resolve được các string này thành class thật khi TẤT CẢ
các file model (user.py, project.py, project_member.py, task.py) đã
được import ít nhất 1 lần vào cùng chương trình.

=> Ở nơi khởi tạo DB (vd: main.py hoặc db/session.py trước khi gọi
   Base.metadata.create_all), phải import đủ 4 file:

       from models.base import Base
       from models.user import User
       from models.project import Project
       from models.project_member import ProjectMember
       from models.task import Task

   Thiếu 1 file là SQLAlchemy sẽ báo lỗi "failed to locate a name".
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import String, Boolean, DateTime, Enum

from sqlalchemy.orm import relationship,Mapped,mapped_column

from models.base import Base


class UserRole(str, enum.Enum):
    USER = "USER"
    ADMIN = "ADMIN"


class User(Base):
    __tablename__ = "users"

    id:Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email:Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash:Mapped[str] = mapped_column(String(255), nullable=False)  # luôn lưu hash, không lưu plain text
    full_name:Mapped[str] = mapped_column(String(255), nullable=False)
    role:Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False, default=UserRole.USER)
    is_active:Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at:Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now())

    # --- Quan hệ 2 chiều ---

    # Các project mà user này làm chủ (owner)
    # ngược lại: Project.owner (xem project.py)
    owned_projects = relationship(
        "Project",
        back_populates="owner",
        cascade="all, delete-orphan",
    )

    # Các dòng membership (user tham gia project nào, role gì)
    # ngược lại: ProjectMember.user (xem project_member.py)
    memberships = relationship(
        "ProjectMember",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # Các task được giao cho user này
    # ngược lại: Task.assignee (xem task.py)
    assigned_tasks = relationship(
        "Task",
        back_populates="assignee",
    )

