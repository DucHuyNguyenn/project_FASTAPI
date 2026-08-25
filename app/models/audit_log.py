import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class AuditLog(Base):
    """Lưu lịch sử các thao tác quan trọng trong hệ thống."""

    __tablename__ = "audit_logs"

    # ID riêng của bản ghi lịch sử.
    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    # Người thực hiện thao tác.
    actor_user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False
    )
    # Project liên quan; có thể rỗng với thao tác ngoài project.
    project_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("projects.id"), nullable=True
    )
    # Ví dụ action: CREATE, UPDATE, DELETE, ADD_MEMBER.
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    # Loại đối tượng bị tác động: PROJECT hoặc PROJECT_MEMBER.
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    # ID của đối tượng bị tác động.
    entity_id: Mapped[str] = mapped_column(String(36), nullable=False)
    # Chi tiết bổ sung được lưu dưới dạng chuỗi JSON.
    details: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Thời điểm thao tác xảy ra.
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.now
    )
