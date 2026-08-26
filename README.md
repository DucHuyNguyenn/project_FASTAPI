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

## 8. Checklist Integration Test

**Base URL:** `http://127.0.0.1:8000`

**Chú thích loại case:** 🟢 Đúng (luồng chính) · 🟡 Sai (sai quyền / sai nghiệp vụ) · 🟠 Exception (lỗi validate, not found, token hỏng...) · ⚪ Setup (chuẩn bị dữ liệu)

### Chuẩn bị

- [ ] `GET http://127.0.0.1:8000/docs` — Chạy server và mở Swagger UI.
- [ ] `POST /auth/register` — Đăng ký user `owner@example.com`.
- [ ] `POST /auth/register` — Đăng ký user `member@example.com`.
- [ ] `POST /auth/login` — Đăng nhập từng user, lấy `access_token`.
- [ ] Bấm **Authorize** trong Swagger hoặc set header `Authorization: Bearer <token>` trong Postman.
- [ ] `POST /projects/` — OWNER tạo project, lưu lại `project_id`.
- [ ] `POST /projects/{project_id}/members` — OWNER thêm MEMBER vào project.
- [ ] `POST /projects/{project_id}/tasks` — OWNER tạo task mẫu, lưu lại `task_id`.

### Health và Authentication

| Case | Endpoint | Method | Loại case | Input / Cách test | Kết quả mong đợi |
|---|---|---|---|---|---|
| [ ] Health API | `/health/` | GET | 🟢 Đúng | Gọi trực tiếp, không cần token | `200` |
| [ ] Health DB | `/health/db` | GET | 🟢 Đúng | Gọi trực tiếp, không cần token | `200` |
| [ ] Đăng ký đúng | `/auth/register` | POST | 🟢 Đúng | Email mới + password đúng rule | `201`, trả thông tin user (không có password) |
| [ ] Email trùng | `/auth/register` | POST | 🟡 Sai | Đăng ký lại cùng email đã tồn tại | `400`, message "Email đã tồn tại" |
| [ ] Thiếu field bắt buộc | `/auth/register` | POST | 🟠 Exception | Body thiếu `password` | `422`, chi tiết field lỗi |
| [ ] Email sai định dạng | `/auth/register` | POST | 🟠 Exception | `email: "abc123"` (không có @) | `422`, lỗi validate email |
| [ ] Password quá ngắn | `/auth/register` | POST | 🟠 Exception | `password: "123"` | `422`, lỗi validate password |
| [ ] Đăng nhập đúng | `/auth/login` | POST | 🟢 Đúng | Đúng email/password | `200`, trả `access_token` |
| [ ] Sai mật khẩu | `/auth/login` | POST | 🟡 Sai | Email đúng, password sai | `401`, message "Sai email hoặc mật khẩu" |
| [ ] Email không tồn tại | `/auth/login` | POST | 🟡 Sai | Email chưa từng đăng ký | `401` hoặc `404` tuỳ thiết kế |
| [ ] Body rỗng | `/auth/login` | POST | 🟠 Exception | Gửi `{}` rỗng | `422` |
| [ ] Thiếu token | `/users/me` | GET | 🟡 Sai | Không gửi header `Authorization` | `401` |
| [ ] Token sai định dạng | `/users/me` | GET | 🟠 Exception | `Authorization: Bearer abc.def.ghi` (token giả) | `401`, message token invalid |
| [ ] Token hết hạn | `/users/me` | GET | 🟠 Exception | Dùng token đã hết hạn | `401`, message token expired |

### Project và Member

| Case | Endpoint | Method | Loại case | Input / Cách test | Kết quả mong đợi |
|---|---|---|---|---|---|
| [ ] Tạo project | `/projects/` | POST | 🟢 Đúng | `{"name":"Project A","description":"..."}` | `201`, người tạo tự thành OWNER |
| [ ] Thiếu tên project | `/projects/` | POST | 🟠 Exception | Body thiếu `name` | `422` |
| [ ] Tên rỗng/quá dài | `/projects/` | POST | 🟠 Exception | `name: ""` hoặc chuỗi quá dài | `422`/`400` |
| [ ] Xem project | `/projects/{project_id}` | GET | 🟢 Đúng | Member thuộc project gọi API | `200`, đúng thông tin project |
| [ ] User ngoài project | `/projects/{project_id}` | GET | 🟡 Sai | User chưa thuộc project gọi endpoint | `403` |
| [ ] Project không tồn tại | `/projects/{project_id}` | GET | 🟠 Exception | Dùng `project_id` không có trong DB | `404` |
| [ ] Sửa project (member) | `/projects/{project_id}` | PATCH | 🟡 Sai | MEMBER gọi PATCH đổi tên project | `403` |
| [ ] Sửa project (owner) | `/projects/{project_id}` | PATCH | 🟢 Đúng | OWNER gửi field hợp lệ | `200`, dữ liệu được cập nhật |
| [ ] Sửa field không hợp lệ | `/projects/{project_id}` | PATCH | 🟠 Exception | `name` rỗng hoặc sai kiểu dữ liệu | `422` |
| [ ] Xoá project (owner) | `/projects/{project_id}` | DELETE | 🟢 Đúng | OWNER gọi DELETE | `200`/`204` |
| [ ] Xoá project (member) | `/projects/{project_id}` | DELETE | 🟡 Sai | MEMBER gọi DELETE | `403` |
| [ ] Thêm member | `/projects/{project_id}/members` | POST | 🟢 Đúng | OWNER thêm `user_id` hợp lệ | `201` |
| [ ] Thêm member (member gọi) | `/projects/{project_id}/members` | POST | 🟡 Sai | MEMBER (không phải owner) gọi API | `403` |
| [ ] Thêm trùng member | `/projects/{project_id}/members` | POST | 🟠 Exception | Gửi lại `user_id` đã là member | `400`, "User đã là thành viên" |
| [ ] Thêm user không tồn tại | `/projects/{project_id}/members` | POST | 🟠 Exception | `user_id` ngẫu nhiên không có trong DB | `404` |
| [ ] Danh sách member | `/projects/{project_id}/members` | GET | 🟢 Đúng | Member/Owner gọi API | `200`, kèm role từng người |
| [ ] Xoá member (owner) | `/projects/{project_id}/members/{user_id}` | DELETE | 🟢 Đúng | OWNER xoá 1 member không phải chính mình | `200` |
| [ ] Xoá member (member gọi) | `/projects/{project_id}/members/{user_id}` | DELETE | 🟡 Sai | MEMBER gọi DELETE thành viên khác | `403` |
| [ ] Xoá owner cuối cùng | `/projects/{project_id}/members/{user_id}` | DELETE | 🟠 Exception | OWNER tự xoá chính mình khi là owner duy nhất | `400`, không cho phép xoá owner cuối |

### Task

| Case | Endpoint | Method | Loại case | Input / Cách test | Kết quả mong đợi |
|---|---|---|---|---|---|
| [ ] Tạo task đúng | `/projects/{project_id}/tasks` | POST | 🟢 Đúng | `{"title":"...","due_date":"2026-09-01","priority":"HIGH"}` | `201`, status mặc định (VD `TODO`) |
| [ ] Status sai | `/projects/{project_id}/tasks` | POST | 🟡 Sai | `status: "BLOCKED"` (không thuộc enum) | `400`/`422` |
| [ ] Priority sai | `/projects/{project_id}/tasks` | POST | 🟡 Sai | `priority: "URGENT"` (không thuộc enum) | `400`/`422` |
| [ ] Assignee ngoài project | `/projects/{project_id}/tasks` | POST | 🟡 Sai | `assignee_id` chưa thuộc project | `403` |
| [ ] Thiếu title | `/projects/{project_id}/tasks` | POST | 🟠 Exception | Body không có `title` | `422` |
| [ ] due_date sai format | `/projects/{project_id}/tasks` | POST | 🟠 Exception | `due_date: "01-09-2026"` (sai ISO) | `422` |
| [ ] Project không tồn tại | `/projects/{project_id}/tasks` | POST | 🟠 Exception | `project_id` không có trong DB | `404` |
| [ ] Lấy chi tiết | `/tasks/{task_id}` | GET | 🟢 Đúng | Member thuộc project gọi GET | `200`, đầy đủ thông tin task |
| [ ] User ngoài project | `/tasks/{task_id}` | GET | 🟡 Sai | User chưa thuộc project gọi GET | `403` |
| [ ] Task không tồn tại | `/tasks/{task_id}` | GET | 🟠 Exception | `task_id` không có trong DB | `404` |
| [ ] Lọc và tìm kiếm | `/projects/{project_id}/tasks?status=DONE&priority=HIGH&search=login` | GET | 🟢 Đúng | Nhiều filter kết hợp | `200`, đúng kết quả lọc |
| [ ] Phân trang/sort | `/projects/{project_id}/tasks?limit=10&offset=0&sort_by=due_date&sort_order=asc` | GET | 🟢 Đúng | Query limit/offset + sort | `200`, đúng thứ tự & số lượng |
| [ ] Filter sai enum | `/projects/{project_id}/tasks?status=BLOCKED` | GET | 🟡 Sai | `status` không thuộc enum | `400`/`422` |
| [ ] Sort field không hợp lệ | `/projects/{project_id}/tasks?sort_by=invalid_field` | GET | 🟡 Sai | `sort_by` không nằm trong danh sách cho phép | `400`/`422` |
| [ ] Limit âm/0 | `/projects/{project_id}/tasks?limit=-1` | GET | 🟠 Exception | `limit=-1` hoặc `limit=0` | `422` |
| [ ] PATCH một phần | `/tasks/{task_id}` | PATCH | 🟢 Đúng | `{"status":"DONE"}` | `200`, field khác giữ nguyên |
| [ ] Assignee cập nhật status | `/tasks/{task_id}` | PATCH | 🟢 Đúng | Assignee đổi status task được giao | `200` |
| [ ] Assignee trái quyền | `/tasks/{task_id}` | PATCH | 🟡 Sai | Assignee sửa `title`/`priority` | `403` |
| [ ] PATCH enum sai | `/tasks/{task_id}` | PATCH | 🟠 Exception | `{"status":"CANCELLED"}` không thuộc enum | `422` |
| [ ] Xoá task (owner) | `/tasks/{task_id}` | DELETE | 🟢 Đúng | OWNER gọi DELETE | `200`/`204` |
| [ ] Xoá task trái quyền | `/tasks/{task_id}` | DELETE | 🟡 Sai | MEMBER/ASSIGNEE gọi DELETE | `403` |
| [ ] Task không tồn tại | `/tasks/{task_id}` | DELETE | 🟠 Exception | `task_id` không có trong DB | `404` |

## 9. Mã lỗi thường gặp

| HTTP | Ý nghĩa |
|---|---|
| 400 | Request không hợp lệ, email/member bị trùng, hoặc xóa OWNER cuối cùng |
| 401 | Chưa đăng nhập hoặc token không hợp lệ |
| 403 | Không đủ quyền |
| 404 | Không tìm thấy project, user hoặc member |
