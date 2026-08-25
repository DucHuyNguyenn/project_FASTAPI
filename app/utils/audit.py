import json

from sqlalchemy.orm import Session

from models.audit_log import AuditLog


def add_audit_log(
    db: Session,
    actor_user_id: str,
    action: str,
    entity_type: str,
    entity_id: str,
    project_id: str | None = None,
    details: dict | None = None,
) -> AuditLog:
    """Thêm log vào cùng transaction với nghiệp vụ đang xử lý."""
    # Chưa commit tại đây để nghiệp vụ lỗi thì log cũng được rollback.
    audit_log = AuditLog(
        actor_user_id=actor_user_id,
        project_id=project_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=json.dumps(details, ensure_ascii=False) if details else None,
    )
    db.add(audit_log)
    return audit_log
