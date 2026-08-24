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

@router.get("/me",response_model=Response[UserResponse])
def get_user(db:Session = Depends(get_db),user:User = Depends(RoleChecker([UserRole.ADMIN,UserRole.USER]))):
    return{
        "status_code":200,
        "message":"Tìm thành công",
        "data":user
    }

@router.get("/", response_model=Response[list[UserResponse]])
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