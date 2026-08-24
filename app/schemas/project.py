from pydantic import BaseModel, ConfigDict, Field

from .user import UserResponse


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(default=None)
    is_deleted: bool = Field(default=False)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None)
    owner_id: str | None = Field(default=None, min_length=1, max_length=36)
    is_deleted: bool | None = Field(default=None)


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    description: str | None = None
    owner: UserResponse