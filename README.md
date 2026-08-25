# FastAPI Project

## 1. Cài đặt và chạy

Yêu cầu Python 3.10 trở lên và MySQL đang chạy.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Tạo file `.env` ở thư mục gốc:

```env
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/task_db
SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Chạy server trên Windows PowerShell:

```powershell
$env:PYTHONPATH = "app"
uvicorn app.main:app --reload
```

Tạo dữ liệu mẫu để test/demo:

```powershell
$env:PYTHONPATH = "app"
python app/seed.py
```

Tài khoản mẫu: `owner@example.com`, `member@example.com`, `outsider@example.com` đều dùng mật khẩu `password123`.

API mặc định chạy tại `http://127.0.0.1:8000`.

Tài liệu tương tác:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## 2. Format response

Các endpoint chính trả về dạng:

```json
{
	"status_code": 200,
	"message": "...",
	"error": null,
	"data": {}
}
```

## 3. Authentication

### Đăng ký

```http
POST /auth/register
Content-Type: application/json
```

```json
{
	"email": "user@example.com",
	"password": "password123",
	"full_name": "Nguyen Van A",
	"role": "USER",
	"is_active": true
}
```

### Đăng nhập

```http
POST /auth/login
Content-Type: application/json
```

```json
{
	"email": "user@example.com",
	"password": "password123"
}
```

Lưu token trong response và gửi ở các API yêu cầu đăng nhập:

```http
Authorization: Bearer <token>
```

## 4. Health check

| Method | Endpoint | Quyền |
|---|---|---|
| GET | `/health/` | Không cần đăng nhập |
| GET | `/health/db` | Không cần đăng nhập |

## 5. Users

| Method | Endpoint | Quyền |
|---|---|---|
| GET | `/users/me` | USER hoặc ADMIN |
| GET | `/users/` | ADMIN |

Danh sách user hỗ trợ query:

```http
GET /users/?search=nguyen&is_active=true
```

## 6. Projects

Tất cả API project bên dưới yêu cầu đăng nhập. Các thao tác sửa và xóa chỉ dành cho OWNER.

### Tạo project

```http
POST /projects/
Authorization: Bearer <token>
Content-Type: application/json
```

```json
{
	"name": "Website project",
	"description": "Xay dung website",
	"is_deleted": false
}
```

### Lấy danh sách project

```http
GET /projects/?search=website
Authorization: Bearer <token>
```

### Lấy một project

```http
GET /projects/{project_id}
Authorization: Bearer <token>
```

Chỉ thành viên của project mới được xem.

### Cập nhật project

Cả `PUT` và `PATCH` đều sử dụng endpoint sau:

```http
PATCH /projects/{project_id}
Authorization: Bearer <token>
Content-Type: application/json
```

```json
{
	"name": "Website project v2",
	"description": "Mo ta moi"
}
```

Các field hợp lệ: `name`, `description`, `is_deleted`. Không được thay đổi `owner_id`.

### Xóa project

```http
DELETE /projects/{project_id}
Authorization: Bearer <token>
```

> Xóa project được thực hiện theo cơ chế soft delete.

## 7. Project members

`project_id` là ID project trong URL. Với API thêm member, body hiện dùng schema `ProjectMemberCreate`.

### Thêm member

Chỉ OWNER mới được thêm user. Không được thêm trùng member trong cùng project.

```http
POST /projects/{project_id}/members
Authorization: Bearer <token>
Content-Type: application/json
```

```json
{
	"project_id": "project-uuid",
	"user_id": "user-uuid",
	"role": "MEMBER"
}
```

`project_id` trong body phải trùng với ID project trong URL. Server luôn tạo member mới với role `MEMBER`.

### Lấy danh sách member

```http
GET /projects/{project_id}/members
```

API query các dòng trong bảng `project_members` theo `project_id` và trả về user cùng role:

```json
{
	"status_code": 200,
	"message": "LẤY DANH SÁCH THÀNH VIÊN THÀNH CÔNG",
	"error": null,
	"data": [
		{
			"user": {
				"id": "user-uuid",
				"full_name": "Nguyen Van A",
				"role": "USER",
				"is_active": true
			},
			"role": "OWNER"
		}
	]
}
```

### Xóa member

Chỉ OWNER mới được xóa member. Không được xóa OWNER cuối cùng của project.

```http
DELETE /projects/{project_id}/members/{user_id}
Authorization: Bearer <token>
```

## 8. Checklist integration test

### Chuẩn bị

- [ ] Chạy server và mở Swagger: `http://127.0.0.1:8000/docs`.
- [ ] Đăng ký 2 user: `owner@example.com`, `member@example.com`.
- [ ] Đăng nhập, lấy token rồi bấm **Authorize** trong Swagger hoặc dùng `Authorization: Bearer <token>` trong Postman.
- [ ] OWNER tạo project, lưu `project_id`.
- [ ] OWNER thêm `member_id` vào project, lưu `task_id` sau khi tạo task.

### Health và authentication

| Case | Cách test | Kết quả mong đợi |
|---|---|---|
| [ ] Health API | `GET /health/` | `200` |
| [ ] Health DB | `GET /health/db` | `200` |
| [ ] Đăng ký đúng | `POST /auth/register` body hợp lệ | `201` |
| [ ] Email trùng | Đăng ký lại cùng email | `400` |
| [ ] Đăng nhập đúng | `POST /auth/login` đúng email/password | `200`, có token |
| [ ] Sai mật khẩu | Login sai password | `401` hoặc lỗi nghiệp vụ tương ứng |
| [ ] Thiếu token | Gọi API cần đăng nhập không có header | `401` |

### Project và member

| Case | Cách test | Kết quả mong đợi |
|---|---|---|
| [ ] Tạo project | OWNER gọi `POST /projects/` | `201` |
| [ ] Xem project | Member gọi `GET /projects/{project_id}` | `200` |
| [ ] User ngoài project | User khác gọi endpoint project | `403` |
| [ ] Sửa project | MEMBER gọi `PATCH /projects/{project_id}` | `403` |
| [ ] Sửa project | OWNER gửi field hợp lệ | `200` |
| [ ] Thêm member | OWNER gọi `POST /projects/{project_id}/members` | `201` |
| [ ] Thêm member | MEMBER gọi endpoint trên | `403` |
| [ ] Thêm trùng member | OWNER thêm lại cùng user | `400` |
| [ ] Xóa member | MEMBER gọi `DELETE /projects/{project_id}/members/{user_id}` | `403` |

### Task

| Case | Cách test | Kết quả mong đợi |
|---|---|---|
| [ ] Tạo task đúng | `POST /projects/{project_id}/tasks` | `201` |
| [ ] Status sai | Gửi `status: "BLOCKED"` | `400` |
| [ ] Priority sai | Gửi `priority: "URGENT"` | `400` |
| [ ] Assignee ngoài project | Gửi `assignee_id` không thuộc project | `403` |
| [ ] Lấy chi tiết | `GET /tasks/{task_id}` bởi member | `200` |
| [ ] User ngoài project | Gọi lấy chi tiết task | `403` |
| [ ] Lọc và tìm kiếm | `GET /projects/{project_id}/tasks?status=DONE&priority=HIGH&search=login` | `200`, đúng kết quả |
| [ ] Phân trang/sort | Thêm `limit=10&offset=0&sort_by=due_date&sort_order=asc` | `200` |
| [ ] Filter sai | `status=BLOCKED` hoặc `sort_by=invalid` | `400` |
| [ ] PATCH một phần | Chỉ gửi `{"status":"DONE"}` | `200`, field khác giữ nguyên |
| [ ] Assignee cập nhật | Assignee cập nhật `status` task được giao | `200` |
| [ ] Assignee trái quyền | Assignee sửa `title` hoặc `priority` | `403` |
| [ ] Xóa task | OWNER gọi `DELETE /tasks/{task_id}` | `200` |
| [ ] Xóa task trái quyền | MEMBER/ASSIGNEE gọi DELETE | `403` |
| [ ] Task không tồn tại | Dùng `task_id` không có trong DB | `404` |

## 9. Mã lỗi thường gặp

| HTTP | Ý nghĩa |
|---|---|
| 400 | Request không hợp lệ, email/member bị trùng, hoặc xóa OWNER cuối cùng |
| 401 | Chưa đăng nhập hoặc token không hợp lệ |
| 403 | Không đủ quyền |
| 404 | Không tìm thấy project, user hoặc member |
