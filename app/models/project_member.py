"""
project_member.py
-------------------
Model ProjectMember - đại diện bảng `project_members`.
Đây là bảng trung gian (association table dạng "object", không phải
Table() thuần) để lưu thêm field role/joined_at cho quan hệ N-N
giữa User và Project.

Khóa chính composite: (project_id, user_id) -> đảm bảo 1 user
không thể join 1 project quá 1 lần.

Quan hệ 2 chiều:
- ProjectMember N---1 Project  -> project.members
- ProjectMember N---1 User     -> user.memberships
"""

import enum
from datetime import datetime


from sqlalchemy import Column, ForeignKey, DateTime, Enum,String

from sqlalchemy.orm import relationship,Mapped,mapped_column

from models.base import Base


class MemberRole(str, enum.Enum):
    OWNER = "OWNER"
    MEMBER = "MEMBER"


class ProjectMember(Base):
    __tablename__ = "project_members"

    project_id:Mapped[str] = mapped_column(String(36), ForeignKey("projects.id"), primary_key=True)
    user_id:Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), primary_key=True)
    role:Mapped[MemberRole] = mapped_column(Enum(MemberRole), nullable=False, default=MemberRole.MEMBER)
    joined_at:Mapped[str] = mapped_column(DateTime, nullable=False, default=datetime.now())

    # --- Quan hệ 2 chiều ---

    # ngược lại: Project.members (xem project.py)
    project = relationship(
        "Project",
        back_populates="members",
    )

    # ngược lại: User.memberships (xem user.py)
    user = relationship(
        "User",
        back_populates="memberships",
    )

    