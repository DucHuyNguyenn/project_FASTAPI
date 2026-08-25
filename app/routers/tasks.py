from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies.authentication_dependence import get_current_user
from models.user import User
from models.task import TaskPriority, TaskStatus
from schemas.respone import Response
from schemas.task import TaskCreate, TaskResponse, TaskUpdate
from services.tasks_service import (
    create_task,
    delete_task,
    get_task_detail,
    get_task_list,
    update_task,
)


router = APIRouter(prefix="/projects", tags=["Tasks"])
router_task = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.post(
    "/{project_id}/tasks",
    status_code=status.HTTP_201_CREATED,
    response_model=Response[TaskResponse],
    summary="Tạo công việc",
    description="Tạo công việc trong project. Assignee phải là thành viên của project.",
    response_description="Công việc vừa tạo",
)
def create_new_task(
    project_id: str,
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = create_task(db, project_id, task_data, current_user)
    return {
        "status_code": status.HTTP_201_CREATED,
        "message": "TẠO TASK THÀNH CÔNG",
        "data": task,
    }


@router.get(
    "/{project_id}/tasks",
    status_code=status.HTTP_200_OK,
    response_model=Response[list[TaskResponse]],
    summary="Lấy danh sách công việc",
    description="Lọc theo status, priority, assignee, tìm theo title, phân trang và sắp xếp. Có thể kết hợp nhiều điều kiện.",
    response_description="Danh sách công việc sau khi lọc",
)
def get_task_listed(
    project_id: str,
    task_status: TaskStatus | None = Query(default=None, alias="status"),
    priority: TaskPriority | None = Query(default=None),
    assignee_id: str | None = Query(default=None, min_length=1, max_length=36),
    search: str | None = Query(default=None, min_length=1),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort_by: Literal["created_at", "due_date"] = Query(default="created_at"),
    sort_order: Literal["asc", "desc"] = Query(default="desc"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tasks = get_task_list(
        db,
        project_id,
        current_user,
        status=task_status,
        priority=priority,
        assignee_id=assignee_id,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    return{
        "status_code":status.HTTP_200_OK,
        "message":"Lấy Danh Sách Thành Công",
        "data":tasks
    }

@router_task.get(
    "/{task_id}",
    status_code=status.HTTP_200_OK,
    response_model=Response[TaskResponse],
    summary="Lấy chi tiết công việc",
    description="Lấy một công việc. Người dùng phải là thành viên của project.",
    response_description="Chi tiết công việc",
)
def get_detail(
    task_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = get_task_detail(db, task_id, current_user)

    return{
        "status_code":status.HTTP_200_OK,
        "message":"LẤY CHI TIẾT TASK THÀNH CÔNG",
        "data": task,
    }


@router_task.patch(
    "/{id}",
    status_code=status.HTTP_200_OK,
    response_model=Response[TaskResponse],
    summary="Cập nhật công việc",
    description="Cập nhật một phần công việc. Field không gửi lên sẽ giữ nguyên giá trị.",
    response_description="Công việc sau khi cập nhật",
)
def edit_task(
    id: str,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = update_task(db, id, task_data, current_user)

    return {
        "status_code": status.HTTP_200_OK,
        "message": "CẬP NHẬT TASK THÀNH CÔNG",
        "data": task,
    }


@router_task.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    response_model=Response[TaskResponse],
    summary="Xóa công việc",
    description="Xóa công việc. Chỉ OWNER của project được phép thực hiện.",
    response_description="Công việc vừa xóa",
)
def remove_task(
    id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = delete_task(db, id, current_user)

    return {
        "status_code": status.HTTP_200_OK,
        "message": "XÓA TASK THÀNH CÔNG",
        "data": task,
    }