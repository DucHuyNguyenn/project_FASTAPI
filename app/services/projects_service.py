from sqlalchemy import or_
from datetime import datetime

from sqlalchemy.orm import Session

from models.project import Project
from models.project_member import MemberRole, ProjectMember
from models.user import User
from schemas.project import ProjectCreate, ProjectResponse, ProjectUpdate
from utils.audit import add_audit_log
from utils.exceptions import BadRequestException,ForbiddenException,NotFoundException,AppException


def create_project(
	project_data: ProjectCreate,
	current_user: User,
	db: Session,
) -> Project:
	project = Project(
		name=project_data.name,
		description=project_data.description,
		owner_id=current_user.id,
		is_deleted=project_data.is_deleted,
	)
	db.add(project)
	db.flush()

	db.add(
		ProjectMember(
			project_id=project.id,
			user_id=current_user.id,
			role=MemberRole.OWNER,
		)
	)
	# Ghi lịch sử trước commit để project, owner membership và audit cùng transaction.
	add_audit_log(
		db,
		actor_user_id=current_user.id,
		action="CREATE",
		entity_type="PROJECT",
		entity_id=project.id,
		project_id=project.id,
		details={"name": project.name},
	)
	db.commit()
	db.refresh(project)
	return project


def get_list_project_you_own(
	db: Session,
	current_user: User,
	search: str | None = None,
) -> list[Project]:
	query = (
		db.query(Project)
		.outerjoin(ProjectMember, ProjectMember.project_id == Project.id)
		.filter(
			or_(
				Project.owner_id == current_user.id,
				ProjectMember.user_id == current_user.id,
			)
		)
		.distinct()
	)

	if search:
		query = query.filter(Project.name.ilike(f"%{search}%"))

	return query.all()


def get_project_id(
	db: Session,
	project_id: str,
	current_user: User,
) -> Project:
	project = db.query(Project).filter(Project.id == project_id).first()
	if project is None:
		raise NotFoundException("Project không tồn tại")

	is_member = (
		db.query(ProjectMember)
		.filter(
			ProjectMember.project_id == project_id,
			ProjectMember.user_id == current_user.id,
		)
		.first()
	)
	if is_member is None:
		raise ForbiddenException("Bạn không phải thành viên của project này")

	return project


def update_project(
	project_id: str,
	project_data: ProjectUpdate,
	current_user: User,
	db: Session,
) -> Project:
	project = _get_project_owned_by_user(db, project_id, current_user)

	update_data = project_data.model_dump(exclude_unset=True)
	if "owner_id" in update_data:
		raise BadRequestException("Không thể thay đổi owner của project")

	for field, value in update_data.items():
		setattr(project, field, value)

	# Lưu các field đã thay đổi, không lưu dữ liệu nhạy cảm.
	add_audit_log(
		db,
		actor_user_id=current_user.id,
		action="UPDATE",
		entity_type="PROJECT",
		entity_id=project.id,
		project_id=project.id,
		details={"fields": list(update_data)},
	)

	db.commit()
	db.refresh(project)
	return project


def delete_project(
	project_id: str,
	current_user: User,
	db: Session,
) -> Project:
	project = _get_project_owned_by_user(db, project_id, current_user)
	project.is_deleted = True
	project.deleted_at = datetime.now()
	# Đây là xóa mềm nên vẫn lưu lại thời điểm và người thực hiện.
	add_audit_log(
		db,
		actor_user_id=current_user.id,
		action="DELETE",
		entity_type="PROJECT",
		entity_id=project.id,
		project_id=project.id,
	)

	db.commit()
	db.refresh(project)
	return project


def _get_project_owned_by_user(
	db: Session,
	project_id: str,
	current_user: User,
) -> Project:
	project = db.query(Project).filter(Project.id == project_id).first()
	if project is None:
		raise NotFoundException("Project không tồn tại")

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
		raise ForbiddenException("Chỉ OWNER mới có quyền sửa hoặc xóa project")

	return project
