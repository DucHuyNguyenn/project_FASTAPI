from pydantic import BaseModel, ConfigDict, Field

from models.project_member import MemberRole
from schemas.user import UserResponse


class ProjectMemberCreate(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=36, description="ID project")
    user_id: str = Field(..., min_length=1, max_length=36, description="ID người dùng")
    role: MemberRole = Field(default=MemberRole.MEMBER, description="Vai trò thành viên")


class ProjectMemberUpdate(BaseModel):
    role: MemberRole | None = Field(default=None, description="Vai trò mới")


class ProjectMemberResponse(BaseModel):
    user: UserResponse = Field(description="Thông tin người dùng")
    role: MemberRole = Field(description="Vai trò thành viên")

    
class ProjectMembersResponse(BaseModel):
    project_name: str = Field(description="Tên project")
    members: list[ProjectMemberResponse] = Field(description="Danh sách thành viên")

    

    