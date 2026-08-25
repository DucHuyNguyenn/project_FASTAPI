from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from models.task import TaskPriority, TaskStatus

from schemas.project import ProjectResponse

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Tiêu đề công việc")
    description: str | None = Field(default=None, description="Mô tả công việc")
    assignee_id: str | None = Field(default=None, min_length=1, max_length=36, description="ID người được giao")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="Trạng thái công việc")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Độ ưu tiên")
    due_date: datetime | None = Field(default=None, description="Hạn hoàn thành")


class TaskUpdate(BaseModel):
    project_id: str | None = Field(default=None, min_length=1, max_length=36, description="ID project mới")
    title: str | None = Field(default=None, min_length=1, max_length=255, description="Tiêu đề mới")
    description: str | None = Field(default=None, description="Mô tả mới")
    assignee_id: str | None = Field(default=None, min_length=1, max_length=36, description="ID người được giao")
    status: TaskStatus | None = Field(default=None, description="Trạng thái mới")
    priority: TaskPriority | None = Field(default=None, description="Độ ưu tiên mới")
    due_date: datetime | None = Field(default=None, description="Hạn hoàn thành mới")


class TaskRespone(BaseModel):
    title:str
    disciption:str
    due_date:datetime


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    title: str
    description: str | None
    assignee_id: str | None
    status: TaskStatus
    priority: TaskPriority
    due_date: datetime | None
    created_at: datetime

    


class ProjectFilter(BaseModel):
    project:ProjectResponse
    task:list[TaskRespone]