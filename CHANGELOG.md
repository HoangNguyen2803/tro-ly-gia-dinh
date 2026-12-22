# Changelog

## [1.0.0] - 2026-12-22
- Hoàn thiện vòng đời vault (`vault-delete`, `vault-rotate-pin`) và kiểm tra SHA-256 bản sao lưu (`verify-backup`).
- Mở rộng bộ kiểm thử `tests/test_core.py` (6/6 test pass, cô lập bằng `tempfile`).
- Bổ sung cầu nối HTTP nội bộ `src/local_api.py` chỉ bind `127.0.0.1`.
- Cập nhật `README.md` với kiến trúc `v1.0`, hướng dẫn chạy `unittest` và `local_api.py`.

## [0.1.0] - 2026-12-19
- Khung giao diện tĩnh, tài liệu `README.md`, `docs/roadmap.md`, `docs/schema.md`, `.gitignore`.
- 6 mô-đun `src/` (`db.py`, `crud_family.py`, `security_vault.py`, `file_io.py`, `health_emergency.py`, `cli.py`).
