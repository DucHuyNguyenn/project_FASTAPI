

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from db.database import get_db

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)

@router.get(
    "/",
    status_code=200,
    response_model=dict[str, int | str],
    summary="Kiểm tra API",
    description="Kiểm tra API đang hoạt động.",
    response_description="Trạng thái API",
)
def get_api_health():
    return {
        "status": 200,
        "message": "API IS RUNNING"
    }

@router.get(
    "/db",
    status_code=200,
    response_model=dict[str, int | str],
    summary="Kiểm tra cơ sở dữ liệu",
    description="Kiểm tra kết nối cơ sở dữ liệu.",
    response_description="Trạng thái cơ sở dữ liệu",
)
def get_db_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {
        "status": 200,
        "message": "DB IS RUNNING"
    }
