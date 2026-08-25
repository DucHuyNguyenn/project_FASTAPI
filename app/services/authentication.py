import bcrypt
from fastapi import Depends
from models.user import User
from schemas.user import UserCreate
from schemas.auth_schemas import LoginForm
from db.database import get_db
from sqlalchemy.orm import Session
from utils.exceptions import BadRequestException
from datetime import datetime, timedelta, timezone
from core.config import settings
import jwt




def hashed_password(password:str):
    return bcrypt.hashpw(password.encode("utf-8"),bcrypt.gensalt(rounds=12)).decode("utf-8")

def validate_email(email:str):
    pass



def reg_user(user:UserCreate,db:Session = Depends(get_db)):
    us = db.query(User).filter(user.email == User.email).first()

    if us:
        raise BadRequestException("Email trùng")
    
    new_us = User(**user.model_dump(exclude={"password"}))
    new_us.password_hash = hashed_password(user.password)
    db.add(new_us)
    db.commit()
    db.refresh(new_us)
    return new_us


def log_user(form:LoginForm,db:Session = Depends(get_db)):
    mail_check = db.query(User).filter(User.email == form.email).first()

    if not mail_check:
        raise BadRequestException("Tài khoản không tồn tại")

    if not mail_check.is_active:
        raise BadRequestException("Tài khoản đã bị vô hiệu hóa")

    password_matches = bcrypt.checkpw(
        form.password.encode("utf-8"),
        mail_check.password_hash.encode("utf-8"),
    )
    if not password_matches:
        raise BadRequestException("Tài khoản hoặc mật khẩu không chính xác")

    now = datetime.now(timezone.utc)
    data = {
        "sub": mail_check.id,
        "role": mail_check.role.value,
        "iat": now,
        "exp": now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES),
    }

    return jwt.encode(data,settings.SECRET_KEY,algorithm=settings.JWT_ALGORITHM)

