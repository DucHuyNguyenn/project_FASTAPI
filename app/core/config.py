from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Đường dẫn tới thư mục gốc của project (chứa file .env)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"

# Đọc config từ biến môi trường / file .env
class Settings(BaseSettings):
    # Cấu hình Database
    DATABASE_URL: str = "mysql+pymysql://root:Huy2110*@localhost:3306/task_db"

    # Cấu hình JWT / Security
    SECRET_KEY: str = "jeiufneiuakehjsneukafhehkj"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()