from sqlalchemy import or_
from sqlalchemy.orm import Session

from models.project import Project
from models.project_member import MemberRole, ProjectMember
from models.user import User
from schemas.project import ProjectCreate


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
