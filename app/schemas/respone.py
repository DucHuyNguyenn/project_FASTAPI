from typing import Generic, TypeVar

from pydantic import BaseModel, Field


DataT = TypeVar("DataT")


class Response(BaseModel, Generic[DataT]):
	status_code: int = Field(..., ge=100, le=599)
	message: str = Field(..., min_length=1)
	error: str | None = Field(default=None)
	data: DataT | None = Field(default=None)
