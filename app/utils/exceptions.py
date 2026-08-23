from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppException(Exception):
	"""Exception gốc cho các lỗi nghiệp vụ của ứng dụng."""

	def __init__(
		self,
		status_code: int,
		message: str,
		error: str | None = None,
		data: Any = None,
	) -> None:
		self.status_code = status_code
		self.message = message
		self.error = error
		self.data = data
		super().__init__(message)


class BadRequestException(AppException):
	"""Dùng khi request không hợp lệ hoặc bị trùng dữ liệu."""

	def __init__(self, message: str = "Bad request", data: Any = None) -> None:
		super().__init__(400, message, "BAD_REQUEST", data)


class ForbiddenException(AppException):
	"""Dùng khi user đã đăng nhập nhưng không có quyền thực hiện thao tác."""

	def __init__(self, message: str = "Forbidden", data: Any = None) -> None:
		super().__init__(403, message, "FORBIDDEN", data)


class NotFoundException(AppException):
	"""Dùng khi không tìm thấy tài nguyên được yêu cầu."""

	def __init__(self, message: str = "Resource not found", data: Any = None) -> None:
		super().__init__(404, message, "NOT_FOUND", data)


def error_response(
	status_code: int,
	message: str,
	error: str | None = None,
	data: Any = None,
) -> JSONResponse:
	# Tất cả handler dùng chung format: mã HTTP, message, mã lỗi và dữ liệu bổ sung.
	return JSONResponse(
		status_code=status_code,
		content={
			"status_code": status_code,
			"message": message,
			"error": error,
			"data": data,
		},
	)


def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
	# Service raise AppException; FastAPI gọi handler này để đổi exception thành response.
	return error_response(exc.status_code, exc.message, exc.error, exc.data)


def http_exception_handler(
	request: Request,
	exc: StarletteHTTPException,
) -> JSONResponse:
	# Xử lý HTTPException do FastAPI/Starlette hoặc endpoint chủ động raise.
	error_names = {400: "BAD_REQUEST", 403: "FORBIDDEN", 404: "NOT_FOUND"}
	return error_response(
		exc.status_code,
		str(exc.detail),
		error_names.get(exc.status_code, "HTTP_ERROR"),
	)


def validation_exception_handler(
	request: Request,
	exc: RequestValidationError,
) -> JSONResponse:
	# Chạy khi dữ liệu path/query/body sai, trước khi endpoint được thực thi.
	return error_response(
		400,
		"Request validation failed",
		"VALIDATION_ERROR",
		exc.errors(),
	)
