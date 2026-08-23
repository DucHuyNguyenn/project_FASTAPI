from pydantic import BaseModel, ConfigDict, Field

from models.project_member import MemberRole
from schemas.user import UserResponse


class ProjectMemberCreate(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=36)
    user_id: str = Field(..., min_length=1, max_length=36)
    role: MemberRole = Field(default=MemberRole.MEMBER)


class ProjectMemberUpdate(BaseModel):
    role: MemberRole | None = Field(default=None)


class ProjectMemberResponse(BaseModel):
    user: UserResponse
    role: MemberRole

    


class ProjectMembersResponse(BaseModel):
    project_name: str
    members: list[ProjectMemberResponse]

    

    