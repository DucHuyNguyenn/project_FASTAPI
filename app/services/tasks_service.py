from sqlalchemy.orm import Session

from models.project import Project
from models.project_member import MemberRole, ProjectMember
from models.task import Task, TaskPriority, TaskStatus
from models.user import User
from schemas.task import TaskCreate, TaskResponse, TaskUpdate
from utils.exceptions import ForbiddenException, NotFoundException


def create_task(
    db: Session,
    project_id: str,
    task_data: TaskCreate,
    current_user: User,
) -> Task:
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise NotFoundException("Project không tồn tại")

    membership = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id,
        )
        .first()
    )
    if membership is None:
        raise ForbiddenException("Bạn không phải thành viên của project này")

    if task_data.assignee_id is not None:
        _ensure_assignee_is_member(db, project_id, task_data.assignee_id)

    task = Task(
        project_id=project_id,
        title=task_data.title,
        description=task_data.description,
        assignee_id=task_data.assignee_id,
        status=task_data.status,
        priority=task_data.priority,
        due_date=task_data.due_date,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(
    db: Session,
    task_id: str,
    task_data: TaskUpdate,
    current_user: User,
) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise NotFoundException("Task không tồn tại")

    # Người dùng phải là thành viên của project hiện tại mới được cập nhật task.
    membership = _get_membership(db, task.project_id, current_user.id)
    if membership is None:
        raise ForbiddenException("Bạn không phải thành viên của project này")

    update_data = task_data.model_dump(exclude_unset=True)
    if membership.role != MemberRole.OWNER:
        # Assignee thông thường chỉ được thay đổi trạng thái của task được giao.
        if task.assignee_id == current_user.id:
            if set(update_data) - {"status"}:
                raise ForbiddenException("Assignee chỉ được cập nhật status của task")
        # Chỉ OWNER mới có quyền chuyển task sang project khác.
        elif "project_id" in update_data:
            raise ForbiddenException("Chỉ OWNER mới được chuyển task sang project khác")

    target_project_id = update_data.get("project_id")
    effective_project_id = target_project_id or task.project_id
    if target_project_id is not None and target_project_id != task.project_id:
        # Khi chuyển project, project đích phải tồn tại và người cập nhật phải thuộc project đó.
        target_project = (
            db.query(Project).filter(Project.id == target_project_id).first()
        )
        if target_project is None:
            raise NotFoundException("Project đích không tồn tại")

        target_membership = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == target_project_id,
                ProjectMember.user_id == current_user.id,
            )
            .first()
        )
        if target_membership is None:
            raise ForbiddenException("Bạn không phải thành viên của project đó")

    # Assignee mới phải là thành viên của project sau khi cập nhật.
    if "assignee_id" in update_data and update_data["assignee_id"] is not None:
        _ensure_assignee_is_member(db, effective_project_id, update_data["assignee_id"])

    # Áp dụng các trường được gửi lên, sau đó lưu và nạp lại task từ database.
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


def _ensure_assignee_is_member(
    db: Session,
    project_id: str,
    assignee_id: str,
) -> None:
    # Không cho phép giao task cho người không thuộc project.
    membership = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == assignee_id,
        )
        .first()
    )
    if membership is None:
        raise ForbiddenException("Assignee phải là thành viên của project")


def _get_membership(
    db: Session,
    project_id: str,
    user_id: str,
) -> ProjectMember | None:
    return (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
        .first()
    )


def delete_task(
    db: Session,
    task_id: str,
    current_user: User,
) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise NotFoundException("Task không tồn tại")

    membership = _get_membership(db, task.project_id, current_user.id)
    if membership is None:
        raise ForbiddenException("Bạn không phải thành viên của project này")
    if membership.role != MemberRole.OWNER:
        raise ForbiddenException("Chỉ OWNER mới được xóa task")

    db.delete(task)
    db.commit()
    return task


def get_task_list(
    db: Session,
    project_id: str,
    current_user: User,
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    assignee_id: str | None = None,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: str = "created_at",
    sort_order: str = "desc",
) -> list[Task]:
    is_available = db.query(Project).filter(Project.id == project_id).first()

    if not is_available:
        raise NotFoundException("Dự án không tồn tại")
    if _get_membership(db, project_id, current_user.id) is None:
        raise ForbiddenException("Bạn không phải thành viên của project này")

    query = db.query(Task).filter(Task.project_id == project_id)

    if status is not None:
        query = query.filter(Task.status == status)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    if assignee_id is not None:
        query = query.filter(Task.assignee_id == assignee_id)
    if search:
        query = query.filter(Task.title.ilike(f"%{search}%"))

    sort_column = {
        "created_at": Task.created_at,
        "due_date": Task.due_date,
    }[sort_by]
    query = query.order_by(
        sort_column.asc() if sort_order == "asc" else sort_column.desc()
    )

    return query.offset(offset).limit(limit).all()

def get_task_detail(
    db: Session,
    task_id: str,
    current_user: User,
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise NotFoundException("Task không tồn tại")

    if _get_membership(db, task.project_id, current_user.id) is None:
        raise ForbiddenException("Bạn không phải thành viên của project này")

    return task