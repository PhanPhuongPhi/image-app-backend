# Image To Video Backend (FastAPI + PostgreSQL + Docker)

Dự án Backend cho hệ thống biến đổi ảnh thành video (Image To Video - ITV) sử dụng FastAPI, PostgreSQL, Azure Storage, đóng gói bằng Docker.

## 🚀 Tính năng chính (Features)

- **Authentication & Security**: Đăng ký, Đăng nhập JWT, Xác thực Email 2FA (OTP 6 số), Mã hóa Bcrypt.
- **Image To Video Generator**: Xử lý bất đồng bộ (Async Job), Polling trạng thái, trừ/hoàn Credit tự động khi tạo thất bại.
- **Video Styles Preset**: Cung cấp danh sách các phong cách (Anime, Cinematic, Cyberpunk, 3D Render).
- **History & Pagination**: Xem danh sách lịch sử video đã tạo, tải về, xóa file (phân trang <= 50 bản ghi/trang).
- **Storage**: Tùy chỉnh linh hoạt giữa **Azure Blob Storage** và **Local Media Storage**.
- **Admin Dashboard API**: Quản lý tài khoản, điều chỉnh số dư Credit, xóa user.

---

## 🛠️ Hướng dẫn khởi chạy bằng Docker (Khuyên dùng)

### 1. Yêu cầu:
- Đã cài đặt [Docker Desktop](https://www.docker.com/products/docker-desktop/).

### 2. Khởi chạy hệ thống:
Mở Terminal tại thư mục `d:\image-app-backend` và chạy lệnh:

```bash
docker-compose up --build
```

Hệ thống sẽ tự động:
1. Khởi tạo container PostgreSQL (`itv_postgres`).
2. Khởi tạo container FastAPI (`itv_fastapi`).
3. Chờ DB sẵn sàng và tự động tạo các Bảng CSDL + Seed sẵn dữ liệu mẫu (`VideoStyles` và Tài khoản Admin).

### 3. Truy cập Swagger UI Documents:
- OpenAPI / Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🔑 Tài khoản mặc định hệ thống (Seed Data)

- **Admin Account**:
  - Email: `admin@itvapp.com`
  - Password: `admin123`
  - Credit: `9999`
