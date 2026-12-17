# Thiết Kế Cơ Sở Dữ Liệu SQLite Cục Bộ (`docs/schema.md`)

Tài liệu này mô tả cấu trúc các bảng `SQLite` dự kiến cho giai đoạn triển khai `src/` bằng **Python**, chạy hoàn toàn local và không đồng bộ ra máy chủ ngoài.

---

## 1. Bảng `family_tasks` — Điều phối việc gia đình
- `id`: khóa chính tự tăng (`INTEGER PRIMARY KEY AUTOINCREMENT`).
- `title`: tên đầu việc cần làm (`TEXT NOT NULL`).
- `owner`: người phụ trách (`TEXT NOT NULL`).
- `priority`: mức độ ưu tiên (`TEXT NOT NULL`, ví dụ: `Thấp`, `Trung bình`, `Cao`).
- `due_date`: hạn hoàn thành (`TEXT`, định dạng `YYYY-MM-DD`, có thể để trống).
- `is_done`: trạng thái hoàn thành (`INTEGER NOT NULL DEFAULT 0`, `0` là chưa xong, `1` là hoàn thành).
- `created_at`: thời điểm tạo (`TEXT NOT NULL`).

---

## 2. Bảng `family_finance` — Chi tiêu & ngân sách sinh hoạt
- `id`: khóa chính tự tăng (`INTEGER PRIMARY KEY AUTOINCREMENT`).
- `tx_type`: loại giao dịch (`TEXT NOT NULL`, `thu` hoặc `chi`).
- `amount`: số tiền (`INTEGER NOT NULL`).
- `note`: nội dung/ghi chú (`TEXT NOT NULL`).
- `tx_date`: ngày giao dịch (`TEXT NOT NULL`, định dạng `YYYY-MM-DD`).
- `created_at`: thời điểm ghi nhận (`TEXT NOT NULL`).

---

## 3. Bảng `health_emergency` — Sổ tay sức khỏe & liên hệ khẩn cấp
- `id`: khóa chính tự tăng (`INTEGER PRIMARY KEY AUTOINCREMENT`).
- `category`: nhóm thông tin (`TEXT NOT NULL`, ví dụ: `emergency`, `medication`, `allergy`).
- `title`: tiêu đề mục (`TEXT NOT NULL`).
- `detail`: nội dung chi tiết (`TEXT NOT NULL`).
- `updated_at`: thời điểm cập nhật gần nhất (`TEXT NOT NULL`).

---

## 4. Bảng `security_vault` — Trợ lý bảo mật cá nhân (Local SQL)
- `id`: khóa chính tự tăng (`INTEGER PRIMARY KEY AUTOINCREMENT`).
- `title`: tên hạng mục kiểm tra hoặc ghi chú bảo mật (`TEXT NOT NULL`).
- `status_level`: mức trạng thái (`TEXT NOT NULL`, ví dụ: `An toàn`, `Cần theo dõi`, `Ưu tiên xử lý`).
- `encrypted_payload`: chuỗi dữ liệu nhạy cảm đã được mã hóa bởi lớp Python trước khi ghi xuống đĩa (`TEXT NOT NULL`).
- `created_at`: thời điểm tạo (`TEXT NOT NULL`).
- `updated_at`: thời điểm cập nhật (`TEXT NOT NULL`).

> **Lưu ý bảo mật:** Không lưu dữ liệu nhạy cảm dạng văn bản thô (plaintext) trong `security_vault`. Mọi thao tác mã hóa và giải mã do lớp xử lý Python thực hiện trong bộ nhớ khi phiên hợp lệ.
