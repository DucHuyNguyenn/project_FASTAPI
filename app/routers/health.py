

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from db.database import get_db

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)

@router.get("/")
def get_api_health():
    return {
        "status": 200,
        "message": "API IS RUNNING"
    }

@router.get("/db")
def get_db_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {
        "status": 200,
        "message": "DB IS RUNNING"
    }
