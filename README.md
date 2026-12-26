# Trợ Lý Gia Đình & Bảo Mật Cá Nhân (Local-First)

> Khung giao diện mô tả chức năng và tương tác tổng thể bằng **HTML + CSS + JS**, kết hợp tài liệu định hướng phát triển thành hệ thống quản lý đời sống gia đình và **trợ lý bảo mật cá nhân chạy hoàn toàn local với cơ sở dữ liệu SQL**, không gửi dữ liệu ra máy chủ bên ngoài.

<p align="right">
  <i>Built to Learn · Created to Make a Difference</i><br>
  <b style="color:#FFFFFF; font-family:cursive; font-size:17px; font-style:italic; letter-spacing:0.8px; text-shadow:1px 1px 2px #555;">Tác giả: Hoang</b>
</p>

![Tests](https://github.com/HoangNguyen2803/tro-ly-gia-dinh/actions/workflows/tests.yml/badge.svg)

## 1. Lý do ra đời & ý nghĩa dự án

- **Lý do ra đời:** Trong sinh hoạt gia đình hằng ngày, các thông tin thiết yếu như phân công việc nhà, quản lý chi tiêu, thực đơn, sổ tay sức khỏe/lịch uống thuốc hay liên hệ khẩn cấp thường nằm rải rác trên nhiều ứng dụng nhắn tin hoặc ghi chú rời rạc. Mặt khác, khi có nhu cầu lưu trữ thông tin cá nhân hoặc mở rộng sang trợ lý bảo mật cá nhân, việc gửi dữ liệu lên máy chủ bên ngoài tiềm ẩn rủi ro về quyền riêng tư và phụ thuộc hạ tầng mạng.
- **Ý nghĩa dự án:** Tạo một nền tảng có định hướng rõ ràng ngay từ đầu: bắt đầu bằng bộ khung giao diện trực quan dễ hình dung trên GitHub, đi kèm tài liệu chi tiết và lộ trình phát triển bài bản để tiến tới một trợ lý chạy hoàn toàn cục bộ trên máy cá nhân, giúp người dùng tự chủ dữ liệu và kiểm soát tốt hơn.

---

## 2. Mục tiêu & tầm nhìn

- **Mục tiêu giai đoạn hiện tại (Khung & tài liệu trên GitHub):** Dựng khung giao diện `HTML + CSS + JS` minh họa các phân hệ và trải nghiệm tương tác tổng thể; xây dựng `README.md` và `docs/roadmap.md` để làm rõ kiến trúc và luồng xử lý.
- **Mục tiêu giai đoạn phát triển thực tế:** Tích hợp **Python** và cơ sở dữ liệu **SQL cục bộ (như SQLite)** để lưu trữ và xử lý dữ liệu trực tiếp trên thiết bị, đồng thời phát triển sâu mảng **trợ lý bảo mật cá nhân** (xác thực cục bộ, mã hóa/giải mã dữ liệu nhạy cảm, nhật ký kiểm tra bảo mật, tương tác tệp).
- **Tầm nhìn:** Xây dựng một trợ lý cá nhân/gia đình gọn nhẹ, chạy offline bền bỉ, giữ trọn dữ liệu nội bộ, dễ bảo trì khi chỉnh sửa và dễ nâng cấp thêm phân hệ theo thời gian.

---

## 3. Khái niệm ```phân hệ``` & mô tả các phân hệ

### Phân hệ là gì?
Trong dự án này, ```phân hệ``` là một nhóm chức năng độc lập tương đối theo từng mảng bài toán riêng biệt (ví dụ: việc gia đình, chi tiêu/thực đơn, sức khỏe/khẩn cấp, bảo mật cá nhân), nhưng tuân thủ chung nguyên tắc lưu trữ cục bộ và quy ước luồng dữ liệu. Việc chia phân hệ giúp tách bạch trách nhiệm, tránh dồn toàn bộ chức năng vào một chỗ gây khó sửa hoặc khó mở rộng.

### Mô tả các phân hệ dự kiến
1. **Phân hệ Điều phối việc gia đình:** Quản lý đầu việc theo ngày/tuần, người phụ trách, mức ưu tiên và trạng thái hoàn thành.
2. **Phân hệ Chi tiêu, ngân sách & thực đơn:** Ghi nhận khoản thu/chi sinh hoạt, theo dõi số dư/ngân sách và gợi ý thực đơn bữa ăn gia đình.
3. **Phân hệ Sổ tay sức khỏe & liên hệ khẩn cấp:** Lưu thông tin sức khỏe cơ bản, lịch nhắc thuốc, lưu ý dị ứng và danh bạ khẩn cấp để tra cứu nhanh.
4. **Phân hệ Trợ lý bảo mật cá nhân (Local SQL):** Ghi nhận nhật ký kiểm tra an toàn cá nhân, checklist bảo mật, ghi chú cấu hình bảo mật và hỗ trợ mã hóa/giải mã dữ liệu nhạy cảm lưu trữ nội bộ.

---

## 4. Nguyên tắc giữ dữ liệu local, lợi ích phần cứng, bảo trì & nâng cấp

### Nguyên tắc giữ dữ liệu local
- **Không thông ra server ngoài để lưu trữ:** Toàn bộ dữ liệu sinh hoạt, thông tin sức khỏe, tệp xử lý và dữ liệu bảo mật cá nhân được lưu trữ và xử lý trực tiếp trên máy ```local```.
- **Chủ động kiểm soát:** Người dùng tự quản lý tệp cơ sở dữ liệu, bản sao lưu và thao tác xuất và nhập tệp trên máy mình.

### Nhẹ nhàng cho phần cứng
- Không phụ thuộc vào dịch vụ máy chủ nặng nề hay các tiến trình nền cồng kềnh liên tục.
- Kết hợp giao diện web tinh gọn với ```Python``` và ```SQLite``` giúp tiết kiệm tài nguyên phần cứng, vận hành mượt mà ngay cả trên thiết bị cấu hình vừa phải hoặc máy đang chạy nhiều môi trường học tập/thực hành.

### Tính dễ bảo trì & nâng cấp
- **Dễ bảo trì:** Tách biệt rõ lớp trình bày và tương tác khung (`HTML + CSS + JS`), tài liệu tổng quan (`README.md`), tài liệu luồng chi tiết (`docs/roadmap.md`) và phần xử lý và lưu trữ phía sau (`src/`). Khi cần sửa một phân hệ, phạm vi ảnh hưởng được khoanh vùng rõ ràng.
- **Dễ nâng cấp:** Mỗi phân hệ và từng luồng thao tác (thêm/sửa/xóa/xác thực/mã hóa/giải mã/tương tác tệp) được mô tả cụ thể từ sớm để dễ mở rộng thêm tính năng mới hoặc nâng cấp sâu chức năng trợ lý bảo mật cá nhân.

---

## 5. Kiến trúc lưu trữ cần những thành phần nào?

Khi triển khai chạy thực tế trên máy cục bộ, kiến trúc lưu trữ cần các thành phần chính sau:
- **Cơ sở dữ liệu SQL cục bộ (SQLite):** Lưu dữ liệu có cấu trúc theo từng bảng phân hệ trên ổ cứng máy cá nhân.
- **Lớp xử lý cục bộ bằng Python:** Nhận yêu cầu thao tác, kiểm tra tính hợp lệ của dữ liệu, thực thi truy vấn SQL, xử lý tệp và điều phối mã hóa/giải mã.
- **Cơ chế xác thực & bảo vệ dữ liệu nhạy cảm:** Kiểm soát truy cập trước khi đọc/ghi dữ liệu nhạy cảm và mã hóa nội dung nhạy cảm trước khi lưu xuống SQLite.
- **Quy ước tệp dữ liệu, sao lưu & loại trừ Git:** Tách rõ tệp dữ liệu/sao lưu cục bộ và cấu hình `.gitignore` để không đưa dữ liệu cá nhân hay tệp SQL lên GitHub.

---

## 6. Cấu trúc thư mục & chức năng từng thành phần
<p align="center">
  <b>CẤU TRÚC DỰ ÁN</b><br>
  <i>Tổ chức · Kiến trúc · Khả năng bảo trì</i>
</p>

```text
tro-ly-gia-dinh/
├── index.html          # Khung cấu trúc giao diện các phân hệ và khu vực mô tả chức năng
├── style.css           # Định dạng giao diện khung mô tả, bố cục và trạng thái hiển thị
├── app.js              # Tương tác giao diện mẫu (chuyển phân hệ, mô phỏng thao tác trên khung)
├── README.md           # Tài liệu tổng quan, tầm nhìn, kiến trúc, cấu trúc và lộ trình dự án
├── .gitignore          # Loại trừ dữ liệu cục bộ, bản sao lưu và tệp xuất
├── docs/
│   ├── roadmap.md      # Tài liệu chi tiết các luồng xử lý (vẽ bằng "->"), CRUD, mã hóa/giải mã và tệp
│   └── schema.md       # Thiết kế bảng SQLite cục bộ
└── src/
    ├── db.py               # Kết nối và khởi tạo SQLite cục bộ
    ├── crud_family.py      # CRUD việc gia đình và thu/chi
    ├── security_vault.py   # PBKDF2, mã hóa/giải mã kèm HMAC cho vault
    ├── file_io.py          # Sao lưu SQLite, xuất JSON và SHA-256
    ├── health_emergency.py # CRUD sổ tay sức khỏe & liên hệ khẩn cấp
    └── cli.py              # Giao diện dòng lệnh cục bộ (offline)
```

<div align="center">   <sub>— SOURCE CODE ORGANIZATION —</sub> </div>
<br>

Về thư mục ```src/```: Thư mục src/ (chứa mã nguồn `Python`, kết nối `SQLite cục bộ`, `xử lý CRUD`, `xác thực/mã hóa/giải mã` và `tương tác tệp` ) được mô tả trong `README.md` và chi tiết hóa trong `docs/roadmap.md`, sẽ được triển khai ở các giai đoạn tiếp theo.

## 7. Vai trò của HTML, CSS, JS trên GitHub & lộ trình nâng cấp
### HTML + CSS + JS làm gì trên GitHub?

Thay vì chỉ đọc mô tả bằng chữ, bộ khung ```HTML + CSS + JS``` giúp người xem trên GitHub nhìn thấy ngay cách chia phân hệ, bố cục giao diện và luồng tương tác tổng thể của dự án, tạo nét riêng rõ ràng cho bản mô tả dự án hoặc đồ án ngay từ giai đoạn đầu.

## Lộ trình nâng cấp
[x] Bước hiện tại, khung mô tả & tài liệu nền: Hoàn thiện khung`HTML + CSS + JS` mô tả tổng thể và tài liệu `README.md`.
[x] Tiếp theo, tài liệu luồng xử lý (`docs/roadmap.md`): Trình bày chi tiết các luồng bằng ký hiệu `->` (giao diện, thêm/sửa/xóa/xác thực/mã hóa/giải mã/tương tác tệp).
[x] Giai đoạn sau, bổ sung `.gitignore` & `các tệp mở rộng`: Thêm quy tắc loại trừ tệp cục bộ/nhạy cảm và mở rộng theo từng bước.
[x] Giai đoạn phát triển `src/` (`Python + SQLite local`): Dựng tầng xử lý cục bộ, cơ sở dữ liệu SQLite và hoàn thiện đầy đủ chức năng trợ lý gia đình & trợ lý bảo mật cá nhân chạy local.

## Local CLI (`src/cli.py`)

Chạy trực tiếp tại thư mục gốc dự án (offline, không cần server ngoài):

```bash
python -m src.cli init-db
python -m src.cli task-add --title "Dọn nhà cuối tuần" --owner "Hoàng" --priority "Cao"
python -m src.cli finance-add --type chi --amount 120000 --note "Đi chợ"
python -m src.cli health-add --category emergency --title "Bác sĩ gia đình" --detail "0900000000"
python -m src.cli vault-add --title "Ghi chú PIN" --level "Ưu tiên" --secret "noi-dung-bi-mat" --pin "1234"
python -m src.cli vault-read --id 1 --pin "1234"
python -m src.cli backup
python -m src.cli export-json --prefix "family_export"
```
Lưu ý: data/, backups/, exports/ và __pycache__/ được loại trừ qua .gitignore, không đẩy dữ liệu cá nhân hay bản mã lên GitHub.

## Architecture v1.0 & Verification

- **Local API (127.0.0.1 only):** `python -m src.local_api`
- **Unit tests:** `python -m unittest discover -s tests -v`
- **Lifecycle & integrity CLI:** `vault-rotate-pin`, `vault-delete`, `verify-backup`

## Quick Start (3 bước)

1. Tải mã nguồn về máy:
   ```bash
   git clone [https://github.com/HoangNguyen2803/tro-ly-gia-dinh.git](https://github.com/HoangNguyen2803/tro-ly-gia-dinh.git)
   cd tro-ly-gia-dinh
   ```
a. Chạy kiểm thử tự động (chỉ cần Python 3.10+, không cần pip install):
```bash
python -m unittest discover -s tests -v
```
b. Bật API cục bộ (127.0.0.1:8765) rồi mở index.html:
```bash
python -m src.local_api
```
> Nếu chưa bật local_api.py, index.html vẫn mở bình thường ở chế độ demo offline (không treo giao diện, không gửi dữ liệu ra ngoài).

## Đổi PIN Vault (Bảo mật)
- Mở tab Bảo mật cá nhân (Local SQL) -> mở khóa phiên -> bấm Đổi PIN.
- Bắt buộc nhập đúng ID mục Vault, PIN cũ, PIN mới (tối thiểu 4 ký tự) và xác nhận OK ở hộp thoại cảnh báo trước khi gửi POST /api/vault/rotate-pin.
- PIN cũ/mới không lưu vào localStorage, không ghi log, và bị xóa khỏi ô nhập ngay sau khi xử lý.
