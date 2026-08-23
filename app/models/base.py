"""
base.py
--------
Chứa Base declarative dùng chung cho toàn bộ model.
Mọi file model khác (user.py, project.py, ...) đều import Base từ đây
để SQLAlchemy gom chung metadata -> tạo bảng đúng và đủ khi migrate/create_all.
"""
 
from sqlalchemy.orm import declarative_base
 
# Base dùng chung cho tất cả các model trong dự án
Base = declarative_base()
 