import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any
import hmac

# from db import BASE_DIR, DB_PATH, init_db
try:
    from .db import BASE_DIR, DB_PATH, init_db
except ImportError:
    from db import BASE_DIR, DB_PATH, init_db

BACKUP_DIR = BASE_DIR / "backups"
EXPORT_DIR = BASE_DIR / "exports"

def sha256_file(file_path: Path) -> str:
    """Tính mã băm SHA-256 của tệp để kiểm tra toàn vẹn."""
    digest = hashlib.sha256()
    with file_path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def backup_sqlite_db() -> dict[str, str]:
    """Sao lưu tệp SQLite cục bộ sang thư mục backups/ kèm mã SHA-256."""
    init_db()
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy cơ sở dữ liệu tại: {DB_PATH}")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = BACKUP_DIR / f"assistant_{stamp}.db"
    shutil.copy2(DB_PATH, dest)

    return {
        "backup_path": str(dest),
        "sha256": sha256_file(dest),
    }


def export_non_sensitive_json(payload: dict[str, Any], filename_prefix: str = "family_export") -> dict[str, str]:
    """Xuất dữ liệu gia đình không nhạy cảm ra JSON cục bộ (không xuất plaintext vault)."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = EXPORT_DIR / f"{filename_prefix}_{stamp}.json"

    safe_payload = {
        "exported_at": datetime.now().isoformat(timespec="seconds"),
        "storage_mode": "local-only",
        "data": payload,
    }
    raw_text = json.dumps(safe_payload, ensure_ascii=False, indent=2)
    out_path.write_text(raw_text, encoding="utf-8")

    return {
        "export_path": str(out_path),
        "sha256": sha256_file(out_path),
    }


def read_json_file(file_path: Path, max_bytes: int = 5 * 1024 * 1024) -> dict[str, Any]:
    """Đọc và kiểm tra an toàn tệp JSON cục bộ trước khi nhập."""
    target = Path(file_path)
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp: {target}")
    if target.suffix.lower() != ".json":
        raise ValueError("Chỉ hỗ trợ tệp định dạng .json.")
    if target.stat().st_size > max_bytes:
        raise ValueError("Tệp vượt quá giới hạn dung lượng cho phép.")

    parsed = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError("Cấu trúc JSON không hợp lệ.")
    return parsed

def verify_backup_sha256(backup_path: Path, expected_sha256: str) -> bool:
    """Đối chiếu SHA-256 của tệp sao lưu SQLite với giá trị kỳ vọng."""
    path = Path(backup_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp sao lưu: {path}")

    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            digest.update(chunk)

    actual_hex = digest.hexdigest().lower()
    expected_hex = expected_sha256.strip().lower()
    return hmac.compare_digest(actual_hex, expected_hex)