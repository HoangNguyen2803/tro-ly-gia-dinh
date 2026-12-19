from datetime import datetime
from typing import Any, Optional

try:
    from .db import get_connection, init_db
except ImportError:
    from db import get_connection, init_db

VALID_CATEGORIES = ("emergency", "medication", "allergy")


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def add_health_record(category: str, title: str, detail: str) -> int:
    """Thêm bản ghi sức khỏe hoặc liên hệ khẩn cấp vào bảng health_emergency."""
    cat_clean = category.strip().lower()
    title_clean = title.strip()
    detail_clean = detail.strip()

    if cat_clean not in VALID_CATEGORIES:
        raise ValueError("Nhóm thông tin chỉ chấp nhận: emergency, medication hoặc allergy.")
    if not title_clean or not detail_clean:
        raise ValueError("Tiêu đề và nội dung chi tiết không được để trống.")

    init_db()
    now = _now_iso()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO health_emergency (category, title, detail, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (cat_clean, title_clean, detail_clean, now),
        )
        return int(cur.lastrowid)


def list_health_records(category: Optional[str] = None) -> list[dict[str, Any]]:
    """Lấy danh sách bản ghi sức khỏe/khẩn cấp, có thể lọc theo category."""
    init_db()
    with get_connection() as conn:
        if category:
            cat_clean = category.strip().lower()
            rows = conn.execute(
                """
                SELECT id, category, title, detail, updated_at
                FROM health_emergency
                WHERE category = ?
                ORDER BY id DESC
                """,
                (cat_clean,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, category, title, detail, updated_at
                FROM health_emergency
                ORDER BY id DESC
                """
            ).fetchall()
        return [dict(r) for r in rows]


def update_health_record(record_id: int, category: str, title: str, detail: str) -> bool:
    """Cập nhật bản ghi sức khỏe/khẩn cấp theo id."""
    cat_clean = category.strip().lower()
    title_clean = title.strip()
    detail_clean = detail.strip()

    if cat_clean not in VALID_CATEGORIES:
        raise ValueError("Nhóm thông tin chỉ chấp nhận: emergency, medication hoặc allergy.")
    if not title_clean or not detail_clean:
        raise ValueError("Tiêu đề và nội dung chi tiết không được để trống.")

    init_db()
    now = _now_iso()
    with get_connection() as conn:
        cur = conn.execute(
            """
            UPDATE health_emergency
            SET category = ?, title = ?, detail = ?, updated_at = ?
            WHERE id = ?
            """,
            (cat_clean, title_clean, detail_clean, now, record_id),
        )
        return cur.rowcount > 0


def delete_health_record(record_id: int) -> bool:
    """Xóa bản ghi sức khỏe/khẩn cấp theo id."""
    init_db()
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM health_emergency WHERE id = ?", (record_id,))
        return cur.rowcount > 0