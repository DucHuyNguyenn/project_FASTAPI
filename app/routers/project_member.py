from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies.authentication_dependence import get_current_user
from models.user import User
from schemas.project_member import (
    ProjectMemberCreate,
    ProjectMemberResponse,
)
from schemas.respone import Response
from services.project_members_service import (
    delete_project_member,
    get_project_members,
    post_project_member,
)


router = APIRouter(prefix="/projects",tags=["Project Members"])


@router.post(
    "/{id}/members",
    status_code=status.HTTP_201_CREATED,
    response_model=Response[ProjectMemberResponse],
)
def add_new_teamate(
    id: str,
    member_data: ProjectMemberCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    member = post_project_member(db, id, member_data, current_user)
    return {
        "status_code": status.HTTP_201_CREATED,
        "message": "THÊM THÀNH VIÊN THÀNH CÔNG",
        "data": member,
    }


@router.get(
    "/{id}/members",
    response_model=Response[list[ProjectMemberResponse]],
)
def list_project_members(
    id: str,
    db: Session = Depends(get_db),
):
    members = get_project_members(db, id)
    return {
        "status_code": status.HTTP_200_OK,
        "message": "LẤY DANH SÁCH THÀNH VIÊN THÀNH CÔNG",
        "data": members,
    }


@router.delete(
    "/{id}/members/{user_id}",
    response_model=Response[ProjectMemberResponse],
)
def remove_project_member(
    id: str,
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    member = delete_project_member(db, id, user_id, current_user)
    return {
        "status_code": status.HTTP_200_OK,
        "message": "XÓA THÀNH VIÊN THÀNH CÔNG",
        "data": member,
    }