from sqlalchemy import or_
from sqlalchemy.orm import Session

from models.user import User


def get_users(
    db: Session,
    search: str | None = None,
    is_active: bool | None = None,
) -> list[User]:
    query = db.query(User)

    if search and search.strip():
        search_pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                User.full_name.ilike(search_pattern),
                User.email.ilike(search_pattern),
            )
        )

    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    return query.order_by(User.created_at.desc()).all()