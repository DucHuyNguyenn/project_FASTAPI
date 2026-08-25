from pydantic import BaseModel, ConfigDict, Field

from .user import UserResponse


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Tên project")
    description: str | None = Field(default=None, description="Mô tả project")
    is_deleted: bool = Field(default=False, description="Đánh dấu đã xóa")


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255, description="Tên mới")
    description: str | None = Field(default=None, description="Mô tả mới")
    
    is_deleted: bool | None = Field(default=None, description="Trạng thái xóa")


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str = Field(description="Tên project")
    description: str | None = Field(default=None, description="Mô tả project")
    owner: UserResponse = Field(description="OWNER của project")