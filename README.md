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

## 8. Mã lỗi thường gặp

| HTTP | Ý nghĩa |
|---|---|
| 400 | Request không hợp lệ, email/member bị trùng, hoặc xóa OWNER cuối cùng |
| 401 | Chưa đăng nhập hoặc token không hợp lệ |
| 403 | Không đủ quyền |
| 404 | Không tìm thấy project, user hoặc member |
