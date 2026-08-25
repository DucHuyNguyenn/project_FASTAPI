
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.project import Project
from models.project_member import MemberRole, ProjectMember
from models.user import User
from schemas.project_member import ProjectMemberCreate
from utils.audit import add_audit_log
from utils.exceptions import BadRequestException, ForbiddenException, NotFoundException


def post_project_member(
    db: Session,
    project_id: str,
    member_data: ProjectMemberCreate,
    current_user: User,
) -> ProjectMember:
    if member_data.project_id != project_id:
        raise BadRequestException("Project ID trong body không khớp với URL")

    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise NotFoundException("Không tìm thấy dự án")

    owner_membership = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id,
            ProjectMember.role == MemberRole.OWNER,
        )
        .first()
    )
    if owner_membership is None:
        raise ForbiddenException("Chỉ OWNER mới có thể thêm thành viên")

    user = db.query(User).filter(User.id == member_data.user_id).first()
    if user is None or not user.is_active:
        raise NotFoundException("Không tìm thấy người dùng")

    is_duplicate = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == member_data.user_id,
        )
        .first()
    )
    if is_duplicate is not None:
        raise BadRequestException("Member ID đã tồn tại")

    new_projectmem = ProjectMember(
        project_id=project_id,
        user_id=member_data.user_id,
        role=MemberRole.MEMBER,
    )
    db.add(new_projectmem)
	# Log được thêm trước commit để không có log nếu thêm member thất bại.
    add_audit_log(
        db,
        actor_user_id=current_user.id,
        action="ADD_MEMBER",
        entity_type="PROJECT_MEMBER",
        entity_id=member_data.user_id,
        project_id=project_id,
        details={"role": MemberRole.MEMBER.value},
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise BadRequestException("Member ID đã tồn tại") from None

    db.refresh(new_projectmem)
    return new_projectmem


def get_project_members(
    db: Session,
    project_id: str,
) -> list[ProjectMember]:
    return (
        db.query(ProjectMember)
        .filter(ProjectMember.project_id == project_id)
        .all()
    )


def delete_project_member(
    db: Session,
    project_id: str,
    user_id: str,
    current_user: User,
) -> ProjectMember:
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise NotFoundException("Không tìm thấy dự án")

    owner_membership = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id,
            ProjectMember.role == MemberRole.OWNER,
        )
        .first()
    )
    if owner_membership is None:
        raise ForbiddenException("Chỉ OWNER mới có thể xóa thành viên")

    member = (
        db.query(ProjectMember)
        .filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
        .first()
    )
    if member is None:
        raise NotFoundException("Thành viên không tồn tại trong project")

    if member.role == MemberRole.OWNER:
        owner_count = (
            db.query(ProjectMember)
            .filter(
                ProjectMember.project_id == project_id,
                ProjectMember.role == MemberRole.OWNER,
            )
            .count()
        )
        if owner_count <= 1:
            raise BadRequestException("Không thể xóa OWNER cuối cùng của project")

    # Lưu role cũ trước khi xóa membership.
    add_audit_log(
        db,
        actor_user_id=current_user.id,
        action="REMOVE_MEMBER",
        entity_type="PROJECT_MEMBER",
        entity_id=member.user_id,
        project_id=project_id,
        details={"role": member.role.value},
    )
    db.delete(member)
    db.commit()
    return member
