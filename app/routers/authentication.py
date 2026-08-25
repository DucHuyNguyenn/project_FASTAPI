from fastapi import APIRouter,status,Depends
from models.user import  User
from schemas.user import UserCreate
from db.database import get_db
from sqlalchemy.orm import Session
from schemas.user import UserResponse
from schemas.respone import Response
from schemas.auth_schemas import JWTRespone,LoginForm
from services.authentication import reg_user,log_user
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=Response[UserResponse],
    summary="Đăng ký tài khoản",
    description="Tạo tài khoản người dùng mới.",
    response_description="Tài khoản vừa tạo",
)
def register_account(user:UserCreate,db:Session = Depends(get_db)):
    new_user = reg_user(user,db)
    return{
        "status_code":201,
        "message":"CREATE SUCCEED",
        "data":new_user
    }

@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    response_model=Response[JWTRespone],
    summary="Đăng nhập",
    description="Xác thực thông tin đăng nhập và nhận JWT token.",
    response_description="Token xác thực",
)
def login_account(form:LoginForm,db:Session = Depends(get_db)):
    token = log_user(form,db)
    return{
        "status_code":200,
        "message":"CREATE JWT DONE",
        "data":{"token": token}
    }
