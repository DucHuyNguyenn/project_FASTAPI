from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from db.database import get_db
from dependencies.authentication_dependence import RoleChecker,get_current_admin_user,get_current_user
from models.user import User, UserRole
from schemas.respone import Response
from schemas.user import UserResponse
from services.users import get_users
from utils.exceptions import NotFoundException


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.get(
    "/me",
    status_code=200,
    response_model=Response[UserResponse],
    summary="Lấy thông tin người dùng hiện tại",
    description="Lấy thông tin tài khoản đang đăng nhập.",
    response_description="Thông tin người dùng",
)
def get_user(db:Session = Depends(get_db),user:User = Depends(RoleChecker([UserRole.ADMIN,UserRole.USER]))):
    return{
        "status_code":200,
        "message":"Tìm thành công",
        "data":user
    }

@router.get(
    "/",
    status_code=200,
    response_model=Response[list[UserResponse]],
    summary="Lấy danh sách người dùng",
    description="Lọc danh sách người dùng theo tên, email hoặc trạng thái hoạt động. Chỉ ADMIN được truy cập.",
    response_description="Danh sách người dùng",
)
def list_users(
    search: str | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(RoleChecker([UserRole.ADMIN])),
):
    users = get_users(db, search, is_active)
    return {
        "status_code": 200,
        "message": "LẤY DANH SÁCH USER THÀNH CÔNG",
        "data": users,
    }