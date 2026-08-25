from datetime import datetime, timedelta

from db.database import Base, SessionLocal, engine
from models.project import Project
from models.project_member import MemberRole, ProjectMember
from models.task import Task, TaskPriority, TaskStatus
from models.user import User, UserRole
from services.authentication import hashed_password


# Tạo bảng nếu database chưa được khởi tạo.
Base.metadata.create_all(bind=engine)


SEED_USERS = [
    {
        "email": "owner@example.com",
        "password": "password123",
        "full_name": "Demo Owner",
        "role": UserRole.USER,
    },
    {
        "email": "member@example.com",
        "password": "password123",
        "full_name": "Demo Member",
        "role": UserRole.USER,
    },
    {
        "email": "outsider@example.com",
        "password": "password123",
        "full_name": "Demo Outsider",
        "role": UserRole.USER,
    },
]


def get_or_create_user(db, user_data):
    # Tìm theo email để chạy seed nhiều lần vẫn an toàn.
    user = db.query(User).filter(User.email == user_data["email"]).first()
    if user is None:
        user = User(
            email=user_data["email"],
            password_hash=hashed_password(user_data["password"]),
            full_name=user_data["full_name"],
            role=user_data["role"],
            is_active=True,
        )
        db.add(user)
        db.flush()
    return user


def get_or_create_membership(db, project_id, user_id, role):
    # Mỗi user chỉ có một membership trong một project.
    membership = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
        .first()
    )
    if membership is None:
        membership = ProjectMember(
            project_id=project_id,
            user_id=user_id,
            role=role,
        )
        db.add(membership)
    return membership


def get_or_create_task(db, project_id, title, **task_data):
    # Tìm theo project + title để không tạo task trùng khi chạy lại.
    task = (
        db.query(Task)
        .filter(Task.project_id == project_id, Task.title == title)
        .first()
    )
    if task is None:
        task = Task(project_id=project_id, title=title, **task_data)
        db.add(task)
    return task


def seed():
    db = SessionLocal()
    try:
        # Tạo các tài khoản dùng để test quyền OWNER, MEMBER và outsider.
        users = {user_data["email"]: get_or_create_user(db, user_data) for user_data in SEED_USERS}
        db.flush()

        owner = users["owner@example.com"]
        member = users["member@example.com"]

        # OWNER là chủ project và đồng thời có membership role OWNER.
        project = (
            db.query(Project)
            .filter(
                Project.name == "Demo Task Project",
                Project.owner_id == owner.id,
            )
            .first()
        )
        if project is None:
            project = Project(
                name="Demo Task Project",
                description="Project mẫu để test API task",
                owner_id=owner.id,
            )
            db.add(project)
            db.flush()

        get_or_create_membership(db, project.id, owner.id, MemberRole.OWNER)
        get_or_create_membership(db, project.id, member.id, MemberRole.MEMBER)

        # Tạo đủ trạng thái, priority và một task chưa được gán.
        get_or_create_task(
            db,
            project.id,
            "Thiết kế giao diện đăng nhập",
            description="Task mẫu đang chờ xử lý",
            assignee_id=member.id,
            status=TaskStatus.TODO,
            priority=TaskPriority.HIGH,
            due_date=datetime.now() + timedelta(days=3),
        )
        get_or_create_task(
            db,
            project.id,
            "Viết API đăng nhập",
            description="Task mẫu đang thực hiện",
            assignee_id=member.id,
            status=TaskStatus.IN_PROGRESS,
            priority=TaskPriority.MEDIUM,
            due_date=datetime.now() + timedelta(days=5),
        )
        get_or_create_task(
            db,
            project.id,
            "Kiểm thử API task",
            description="Task mẫu đã hoàn thành",
            assignee_id=None,
            status=TaskStatus.DONE,
            priority=TaskPriority.LOW,
            due_date=datetime.now() - timedelta(days=1),
        )

        db.commit()
        print("Seed thành công")
        print(f"Project ID: {project.id}")
        print("Owner: owner@example.com / password123")
        print("Member/assignee: member@example.com / password123")
        print("Outsider: outsider@example.com / password123")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
