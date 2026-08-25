from pydantic import BaseModel, ConfigDict, Field

from models.user import UserRole


class UserCreate(BaseModel):
    email: str = Field(..., min_length=3, max_length=255, description="Email người dùng")
    password: str = Field(..., min_length=8, max_length=255, description="Mật khẩu")
    full_name: str = Field(..., min_length=1, max_length=255, description="Họ và tên")
    role: UserRole = Field(default=UserRole.USER, description="Vai trò hệ thống")
    is_active: bool = Field(default=True, description="Tài khoản đang hoạt động")


class UserUpdate(BaseModel):
    email: str | None = Field(default=None, min_length=3, max_length=255, description="Email mới")
    password: str | None = Field(default=None, min_length=8, max_length=255, description="Mật khẩu mới")
    full_name: str | None = Field(default=None, min_length=1, max_length=255, description="Họ và tên mới")
    role: UserRole | None = Field(default=None, description="Vai trò mới")
    is_active: bool | None = Field(default=None, description="Trạng thái hoạt động")


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str = Field(description="ID người dùng")
    full_name: str = Field(description="Họ và tên")
    role: UserRole = Field(description="Vai trò hệ thống")
    is_active: bool = Field(description="Tài khoản đang hoạt động")