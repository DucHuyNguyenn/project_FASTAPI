from typing import Generic, TypeVar

from pydantic import BaseModel, Field


DataT = TypeVar("DataT")


class Response(BaseModel, Generic[DataT]):
	status_code: int = Field(..., ge=100, le=599, description="Mã trạng thái HTTP")
	message: str = Field(..., min_length=1, description="Thông báo kết quả")
	error: str | None = Field(default=None, description="Mã lỗi nếu có")
	data: DataT | None = Field(default=None, description="Dữ liệu trả về")
