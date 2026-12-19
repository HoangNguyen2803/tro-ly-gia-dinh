from datetime import datetime
from typing import Any, Optional

# from db import get_connection, init_db
try:
    from .db import get_connection, init_db
except ImportError:
    from db import get_connection, init_db


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def add_task(title: str, owner: str, priority: str = "Trung bình", due_date: Optional[str] = None) -> int:
    """Thêm đầu việc gia đình mới vào bảng family_tasks."""
    title_clean = title.strip()
    owner_clean = owner.strip()
    if not title_clean or not owner_clean:
        raise ValueError("Tên công việc và người phụ trách không được để trống.")

    init_db()
    now = _now_iso()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO family_tasks (title, owner, priority, due_date, is_done, created_at)
            VALUES (?, ?, ?, ?, 0, ?)
            """,
            (title_clean, owner_clean, priority.strip(), due_date, now),
        )
        return int(cur.lastrowid)


def list_tasks() -> list[dict[str, Any]]:
    """Lấy danh sách toàn bộ đầu việc gia đình."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, owner, priority, due_date, is_done, created_at FROM family_tasks ORDER BY id DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def toggle_task_done(task_id: int) -> bool:
    """Đổi trạng thái hoàn thành (0 <-> 1) của đầu việc theo id."""
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT is_done FROM family_tasks WHERE id = ?", (task_id,)).fetchone()
        if not row:
            return False
        new_val = 0 if row["is_done"] else 1
        conn.execute("UPDATE family_tasks SET is_done = ? WHERE id = ?", (new_val, task_id))
        return True


def update_task(task_id: int, title: str, owner: str, priority: str, due_date: Optional[str] = None) -> bool:
    """Sửa thông tin đầu việc theo id."""
    title_clean = title.strip()
    owner_clean = owner.strip()
    if not title_clean or not owner_clean:
        raise ValueError("Tên công việc và người phụ trách không được để trống.")

    init_db()
    with get_connection() as conn:
        cur = conn.execute(
            """
            UPDATE family_tasks
            SET title = ?, owner = ?, priority = ?, due_date = ?
            WHERE id = ?
            """,
            (title_clean, owner_clean, priority.strip(), due_date, task_id),
        )
        return cur.rowcount > 0


def delete_task(task_id: int) -> bool:
    """Xóa đầu việc theo id."""
    init_db()
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM family_tasks WHERE id = ?", (task_id,))
        return cur.rowcount > 0


def add_finance(tx_type: str, amount: int, note: str, tx_date: Optional[str] = None) -> int:
    """Ghi nhận khoản thu hoặc chi vào bảng family_finance."""
    tx_type_clean = tx_type.strip().lower()
    note_clean = note.strip()
    if tx_type_clean not in ("thu", "chi"):
        raise ValueError("Loại giao dịch chỉ chấp nhận 'thu' hoặc 'chi'.")
    if not isinstance(amount, int) or amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương.")
    if not note_clean:
        raise ValueError("Nội dung giao dịch không được để trống.")

    init_db()
    now = _now_iso()
    date_str = tx_date or datetime.now().strftime("%Y-%m-%d")
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO family_finance (tx_type, amount, note, tx_date, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (tx_type_clean, amount, note_clean, date_str, now),
        )
        return int(cur.lastrowid)


def list_finance() -> list[dict[str, Any]]:
    """Lấy danh sách các khoản thu/chi."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, tx_type, amount, note, tx_date, created_at FROM family_finance ORDER BY id DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def delete_finance(finance_id: int) -> bool:
    """Xóa một khoản thu/chi theo id."""
    init_db()
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM family_finance WHERE id = ?", (finance_id,))
        return cur.rowcount > 0