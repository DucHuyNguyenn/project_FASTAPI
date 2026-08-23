from datetime import datetime

from pydantic import BaseModel, Field

from models.task import TaskPriority, TaskStatus

from schemas.project import ProjectResponse

class TaskCreate(BaseModel):
    project_id: str = Field(..., min_length=1, max_length=36)
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(default=None)
    assignee_id: str | None = Field(default=None, min_length=1, max_length=36)
    status: TaskStatus = Field(default=TaskStatus.TODO)
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    due_date: datetime | None = Field(default=None)


class TaskUpdate(BaseModel):
    project_id: str | None = Field(default=None, min_length=1, max_length=36)
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None)
    assignee_id: str | None = Field(default=None, min_length=1, max_length=36)
    status: TaskStatus | None = Field(default=None)
    priority: TaskPriority | None = Field(default=None)
    due_date: datetime | None = Field(default=None)


class TaskRespone(BaseModel):
    title:str
    disciption:str
    due_date:datetime
class ProjectFilter(BaseModel):
    project:ProjectResponse
    task:list[TaskRespone]