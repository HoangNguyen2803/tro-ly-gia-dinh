# Chi Tiết Các Luồng Xử Lý (`docs/roadmap.md`)

Tài liệu này mô tả chi tiết các luồng xử lý của dự án **Trợ Lý Gia Đình & Bảo Mật Cá Nhân (Local-First)** bằng ký hiệu `->`. Ở giai đoạn hiện tại trên GitHub, `HTML + CSS + JS` đóng vai trò khung mô tả chức năng và giao diện tương tác tổng thể; ở các giai đoạn tiếp theo khi triển khai thư mục `src/`, hệ thống sẽ kết nối với **Python** và cơ sở dữ liệu **SQLite** chạy hoàn toàn cục bộ, không gửi dữ liệu ra máy chủ ngoài.

---

## 1. Luồng tổng thể: HTML, CSS, JS, Python và SQLite

### 1.1. Giai đoạn khung mô tả trên GitHub (Hiện tại)
- Mở trang `index.html` -> `HTML` (dựng khung các phân hệ) + `style.css` (định dạng bố cục & trạng thái giao diện) -> `app.js` (xử lý chuyển tab, thao tác mô phỏng trên bộ nhớ tạm trình duyệt) -> Người dùng quan sát và bấm thử trực tiếp trên trình duyệt.

### 1.2. Giai đoạn chạy cục bộ với Python + SQLite (Khi triển khai `src/`)
- Người dùng mở giao diện local -> `HTML` + `CSS` hiển thị trang -> `JS` gửi yêu cầu thao tác tới lớp xử lý `Python` (`src/`) -> `Python` kiểm tra tính hợp lệ và phân quyền/phiên -> Thực thi truy vấn đọc/ghi với `SQLite` (tệp `.db` lưu trên máy local) -> `SQLite` trả kết quả về `Python` -> `Python` phản hồi dữ liệu cho `JS` -> `JS` cập nhật lại nội dung và trạng thái hiển thị trên `HTML` + `CSS`.

*(Lưu ý: Toàn bộ chuỗi `JS -> Python -> SQLite -> Python -> JS` diễn ra nội bộ trên máy cá nhân, không đẩy dữ liệu ra server ngoài.)*

---

## 2. Luồng Thêm / Sửa / Xóa trên giao diện

### 2.1. Luồng Thêm bản ghi mới
- Người dùng nhập thông tin vào biểu mẫu trên `HTML` -> Nhấn nút lưu/thêm -> `JS` bắt sự kiện gửi, kiểm tra dữ liệu bắt buộc/định dạng cơ bản và cập nhật phản hồi giao diện qua `CSS` -> (Giai đoạn `src/`) `JS` gửi dữ liệu sang `Python` -> `Python` kiểm tra hợp lệ và chuẩn hóa -> Thực thi lệnh `INSERT` vào bảng tương ứng trên `SQLite` -> `SQLite` lưu và trả về bản ghi kèm `id` -> `Python` gửi kết quả cho `JS` -> `JS` hiển thị mục mới lên `HTML`.

### 2.2. Luồng Sửa bản ghi hiện có
- Người dùng chọn mục cần chỉnh sửa trên `HTML` -> `JS` mở biểu mẫu chỉnh sửa và điền sẵn dữ liệu hiện tại của mục đó -> Người dùng sửa nội dung và xác nhận -> `JS` kiểm tra dữ liệu sau sửa -> (Giai đoạn `src/`) `JS` gửi `id` cùng nội dung mới sang `Python` -> `Python` kiểm tra bản ghi tồn tại và dữ liệu hợp lệ -> Thực thi lệnh `UPDATE` theo `id` trên `SQLite` -> `Python` trả trạng thái cập nhật -> `JS` cập nhật lại dòng/mục hiển thị trên `HTML`.

### 2.3. Luồng Xóa bản ghi
- Người dùng nhấn nút xóa trên một mục ở `HTML` -> `JS` yêu cầu xác nhận thao tác để tránh xóa nhầm -> Người dùng xác nhận -> (Giai đoạn `src/`) `JS` gửi `id` mục cần xóa sang `Python` -> `Python` kiểm tra điều kiện xóa -> Thực thi lệnh `DELETE` trên `SQLite` (hoặc cập nhật trạng thái lưu trữ nếu phân hệ yêu cầu giữ lịch sử) -> `Python` báo kết quả về `JS` -> `JS` xóa mục khỏi giao diện `HTML` và tính lại số liệu tổng hợp nếu có.

---

## 3. Luồng Xác thực, Mã hóa và Giải mã

### 3.1. Luồng Xác thực truy cập vùng bảo mật / dữ liệu nhạy cảm
- Người dùng chọn vào phân hệ **Bảo mật cá nhân** trên `HTML` -> `JS` hiển thị khung nhập thông tin xác thực cục bộ (ví dụ: mã PIN / mật khẩu phiên) -> Gửi thông tin xác thực tới `Python` -> `Python` kiểm tra đối chiếu với dữ liệu xác thực đã lưu/băm -> Nếu hợp lệ: mở phiên làm việc nội bộ và báo cho `JS` hiển thị nội dung (`CSS` đổi trạng thái mở khóa); Nếu không hợp lệ: từ chối mở khóa, ghi nhận sự kiện kiểm tra bất thường và giữ trạng thái khóa.

### 3.2. Luồng Mã hóa dữ liệu nhạy cảm trước khi lưu SQLite
- Người dùng nhập ghi chú bảo mật hoặc dữ liệu nhạy cảm trên `HTML` -> `JS` chuyển dữ liệu tới `Python` -> `Python` xác nhận phiên xác thực còn hợp lệ -> Mã hóa nội dung nhạy cảm bằng thuật toán và khóa phù hợp -> Đóng gói chuỗi bản mã (kèm tham số cần thiết như nonce/phiên bản định dạng) -> `Python` ghi bản mã vào bảng `SQLite` cục bộ -> Tệp cơ sở dữ liệu `SQLite` trên đĩa chỉ chứa dữ liệu đã mã hóa, không lưu văn bản thô (plaintext) cho trường nhạy cảm.

### 3.3. Luồng Giải mã khi người dùng xem lại
- Người dùng yêu cầu xem nội dung nhạy cảm trên `HTML` -> `JS` gửi yêu cầu đọc kèm `id` mục và thông tin phiên tới `Python` -> `Python` kiểm tra phiên hợp lệ -> Truy vấn bản ghi đã mã hóa từ `SQLite` -> `Python` thực hiện giải mã trong bộ nhớ -> Trả nội dung đã giải mã cho `JS` hiển thị tạm thời trên `HTML` -> Khi khóa phiên, hết phiên hoặc chuyển/đóng mục: `JS` xóa nội dung hiển thị trên `HTML`, `Python` xóa/giải phóng biến chứa dữ liệu nhạy cảm trong bộ nhớ.

---

## 4. Luồng Tương tác tệp và Xử lý cục bộ

### 4.1. Luồng Đọc / Nhập tệp (Import / Đọc dữ liệu từ tệp)
- Người dùng chọn tệp trên máy cục bộ -> `JS` hoặc `Python` tiếp nhận tệp/đường dẫn -> `Python` kiểm tra định dạng tệp, kích thước và cấu trúc dữ liệu -> Đọc và phân tích nội dung tệp -> Đối chiếu tính hợp lệ/trùng lặp -> Ghi dữ liệu hợp lệ vào `SQLite` hoặc xuất kết quả xử lý -> Báo cáo trạng thái thành công/lỗi về `JS` để hiển thị trên `HTML`.

### 4.2. Luồng Xuất / Ghi tệp và Sao lưu cục bộ (Export / Backup)
- Người dùng bấm xuất dữ liệu hoặc sao lưu cơ sở dữ liệu trên `HTML` -> `JS` gửi yêu cầu tới `Python` -> `Python` truy vấn dữ liệu từ `SQLite` (hoặc thực hiện sao chép/đóng gói tệp cơ sở dữ liệu cục bộ) -> Áp dụng quy tắc xuất (giữ nguyên bản mã hóa đối với dữ liệu nhạy cảm hoặc lọc theo phạm vi chọn) -> Ghi tệp ra thư mục lưu trữ trên máy local -> `Python` xác nhận tệp đã tạo -> `JS` thông báo hoàn tất trên `HTML`.

### 4.3. Luồng Dọn dẹp / Quản lý tệp & Bảo vệ kho GitHub
- Dữ liệu thật (`SQLite` `.db`, tệp sao lưu, dữ liệu cá nhân/gia đình) nằm cục bộ trên máy -> Áp dụng tệp `.gitignore` (bổ sung ở giai đoạn tiếp theo) để loại trừ tệp dữ liệu, tệp nhạy cảm và tệp tạm -> Đẩy lên GitHub chỉ các tệp khung mô tả, tài liệu và mã nguồn an toàn.

---

## 5. Định hướng thư mục `src/` cho giai đoạn phát triển sau

Thư mục `src/` được ghi nhận trong `README.md` và `docs/roadmap.md` để triển khai ở giai đoạn tiếp theo, khi chuyển từ khung mô tả sang vận hành cục bộ thật:
- Tổ chức mã nguồn **Python** theo từng nhóm trách nhiệm: kết nối & khởi tạo bảng `SQLite`, xử lý thêm/sửa/xóa theo phân hệ, xác thực & mã hóa/giải mã, và tương tác/sao lưu tệp.
- Giao diện `HTML + CSS + JS` sẽ lần lượt chuyển các thao tác mô phỏng sang gọi trực tiếp tới các hàm/endpoint xử lý cục bộ trong `src/`.

