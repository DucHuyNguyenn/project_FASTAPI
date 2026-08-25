from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from routers import health, authentication, users, projects, project_member, tasks
from models.project import Project
from models.project_member import ProjectMember
from models.task import Task
from models.user import User
from models.audit_log import AuditLog

from utils.exceptions import (
	AppException,
	app_exception_handler,
	http_exception_handler,
	validation_exception_handler,
    BadRequestException,
    ForbiddenException,
    NotFoundException
)

app = FastAPI(title="FastAPI Project")

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(health.router)
app.include_router(authentication.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(project_member.router)
app.include_router(tasks.router)
app.include_router(tasks.router_task)

from db.database import Base,engine

Base.metadata.create_all(bind=engine)