from fastapi import APIRouter, status, Depends, Query
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies.authentication_dependence import get_current_user
from schemas.project import ProjectResponse, ProjectCreate, ProjectUpdate
from schemas.respone import Response
from models.user import User
from services.projects_service import (
    create_project,
    delete_project,
    get_list_project_you_own,
    get_project_id,
    update_project,
)

router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=Response[ProjectResponse],
    summary="Tạo project",
    description="Tạo project mới và đặt người dùng hiện tại làm OWNER.",
    response_description="Project vừa tạo",
)
def create_new_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = create_project(project_data, current_user, db)
    return {
        "status_code": status.HTTP_201_CREATED,
        "message": "TẠO PROJECT THÀNH CÔNG",
        "data": project,
    }


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=Response[list[ProjectResponse]],
    summary="Lấy danh sách project",
    description="Lấy các project mà người dùng hiện tại sở hữu hoặc tham gia.",
    response_description="Danh sách project",
)
def get_projects(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    projects = get_list_project_you_own(db, current_user, search)
    return {
        "status_code": status.HTTP_200_OK,
        "message": "LẤY DANH SÁCH PROJECT THÀNH CÔNG",
        "data": projects,
    }


@router.get(
    "/{project_id}",
    status_code=status.HTTP_200_OK,
    response_model=Response[ProjectResponse],
    summary="Lấy chi tiết project",
    description="Lấy thông tin một project mà người dùng hiện tại tham gia.",
    response_description="Chi tiết project",
)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = get_project_id(db, project_id, current_user)
    return {
        "status_code": status.HTTP_200_OK,
        "message": "LẤY PROJECT THÀNH CÔNG",
        "data": project,
    }


@router.put(
    "/{project_id}",
    status_code=status.HTTP_200_OK,
    response_model=Response[ProjectResponse],
    summary="Cập nhật project",
    description="Cập nhật project. Chỉ OWNER được thực hiện.",
    response_description="Project sau khi cập nhật",
)
@router.patch(
    "/{project_id}",
    status_code=status.HTTP_200_OK,
    response_model=Response[ProjectResponse],
    summary="Cập nhật một phần project",
    description="Cập nhật một phần project. Field không gửi lên được giữ nguyên.",
    response_description="Project sau khi cập nhật",
)
def edit_project(
    project_id: str,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = update_project(project_id, project_data, current_user, db)
    return {
        "status_code": status.HTTP_200_OK,
        "message": "CẬP NHẬT PROJECT THÀNH CÔNG",
        "data": project,
    }


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_200_OK,
    response_model=Response[ProjectResponse],
    summary="Xóa project",
    description="Xóa mềm project. Chỉ OWNER được thực hiện.",
    response_description="Project vừa xóa",
)
def remove_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = delete_project(project_id, current_user, db)
    return {
        "status_code": status.HTTP_200_OK,
        "message": "XÓA PROJECT THÀNH CÔNG",
        "data": project,
    }
