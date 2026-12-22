import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime
from typing import Any, Optional

# from db import get_connection, init_db
try:
    from .db import get_connection, init_db
except ImportError:
    from db import get_connection, init_db

def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def hash_pin(pin: str, salt_hex: Optional[str] = None) -> dict[str, str]:
    """Tạo bản băm PBKDF2 cho mã PIN/khóa phiên cục bộ."""
    pin_clean = pin.strip()
    if len(pin_clean) < 4:
        raise ValueError("Mã PIN / khóa phiên phải có ít nhất 4 ký tự.")

    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", pin_clean.encode("utf-8"), salt, 200_000)
    return {
        "salt": salt.hex(),
        "hash": dk.hex(),
    }


def verify_pin(pin: str, salt_hex: str, expected_hash_hex: str) -> bool:
    """Đối chiếu mã PIN nhập vào với bản băm đã lưu."""
    check = hash_pin(pin, salt_hex)
    return hmac.compare_digest(check["hash"], expected_hash_hex)


def _derive_subkeys(pin: str, salt: bytes) -> tuple[bytes, bytes]:
    """Tách khóa mã hóa và khóa xác thực toàn vẹn (MAC) từ PIN + salt."""
    master = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt, 200_000, dklen=64)
    return master[:32], master[32:]


def _keystream(enc_key: bytes, nonce: bytes, length: int) -> bytes:
    """Sinh chuỗi khóa giả ngẫu nhiên theo khối SHA-256."""
    out = bytearray()
    counter = 0
    while len(out) < length:
        block = hashlib.sha256(enc_key + nonce + counter.to_bytes(4, "big")).digest()
        out.extend(block)
        counter += 1
    return bytes(out[:length])


def encrypt_secret(plaintext: str, pin: str) -> str:
    """Mã hóa chuỗi nhạy cảm kèm HMAC trước khi ghi vào cột encrypted_payload của SQLite."""
    if not plaintext:
        raise ValueError("Nội dung nhạy cảm không được để trống.")
    if len(pin.strip()) < 4:
        raise ValueError("Cần khóa phiên hợp lệ để mã hóa dữ liệu.")

    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    enc_key, mac_key = _derive_subkeys(pin.strip(), salt)

    raw_bytes = plaintext.encode("utf-8")
    stream = _keystream(enc_key, nonce, len(raw_bytes))
    ciphertext = bytes(a ^ b for a, b in zip(raw_bytes, stream))
    tag = hmac.new(mac_key, salt + nonce + ciphertext, hashlib.sha256).digest()

    envelope = {
        "v": 1,
        "salt": base64.b64encode(salt).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ct": base64.b64encode(ciphertext).decode("ascii"),
        "tag": base64.b64encode(tag).decode("ascii"),
    }
    return json.dumps(envelope, separators=(",", ":"))


def decrypt_secret(encrypted_payload: str, pin: str) -> str:
    """Kiểm tra toàn vẹn HMAC và giải mã dữ liệu nhạy cảm trong bộ nhớ."""
    envelope = json.loads(encrypted_payload)
    if envelope.get("v") != 1:
        raise ValueError("Phiên bản bản mã không được hỗ trợ.")

    salt = base64.b64decode(envelope["salt"])
    nonce = base64.b64decode(envelope["nonce"])
    ciphertext = base64.b64decode(envelope["ct"])
    expected_tag = base64.b64decode(envelope["tag"])

    enc_key, mac_key = _derive_subkeys(pin.strip(), salt)
    actual_tag = hmac.new(mac_key, salt + nonce + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(actual_tag, expected_tag):
        raise ValueError("Sai khóa phiên hoặc dữ liệu bản mã đã bị can thiệp.")

    stream = _keystream(enc_key, nonce, len(ciphertext))
    plain_bytes = bytes(a ^ b for a, b in zip(ciphertext, stream))
    return plain_bytes.decode("utf-8")


def add_security_entry(title: str, status_level: str, secret_note: str, pin: str) -> int:
    """Mã hóa ghi chú nhạy cảm và lưu bản ghi vào bảng security_vault."""
    title_clean = title.strip()
    level_clean = status_level.strip()
    if not title_clean or not level_clean:
        raise ValueError("Tiêu đề và mức trạng thái không được để trống.")

    encrypted_payload = encrypt_secret(secret_note, pin)
    init_db()
    now = _now_iso()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO security_vault (title, status_level, encrypted_payload, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (title_clean, level_clean, encrypted_payload, now, now),
        )
        return int(cur.lastrowid)


def list_security_entries_metadata() -> list[dict[str, Any]]:
    """Lấy danh sách mục bảo mật (không giải mã nội dung nhạy cảm khi chưa cần xem)."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, status_level, created_at, updated_at FROM security_vault ORDER BY id DESC"
        ).fetchall()
        return [dict(r) for r in rows]


def read_decrypted_entry(entry_id: int, pin: str) -> Optional[dict[str, Any]]:
    """Giải mã và trả về một mục bảo mật theo id khi có khóa phiên đúng."""
    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, title, status_level, encrypted_payload, created_at, updated_at FROM security_vault WHERE id = ?",
            (entry_id,),
        ).fetchone()
        if not row:
            return None

        secret_text = decrypt_secret(row["encrypted_payload"], pin)
        return {
            "id": row["id"],
            "title": row["title"],
            "status_level": row["status_level"],
            "secret_note": secret_text,
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }


# def delete_security_entry(entry_id: int) -> bool:
#     """Xóa một bản ghi trong security_vault theo id."""
#     init_db()
#     with get_connection() as conn:
#         cur = conn.execute("DELETE FROM security_vault WHERE id = ?", (entry_id,))
#         return cur.rowcount > 0

def delete_security_entry(entry_id: int, pin: str) -> bool:
    """Xác thực PIN đúng trước khi xóa bản ghi vault."""
    entry = read_decrypted_entry(entry_id, pin)

    if entry is None:
        return False

    init_db()

    with get_connection() as conn:
        cur = conn.execute(
            "DELETE FROM security_vault WHERE id = ?",
            (entry_id,)
        )

        return cur.rowcount > 0

def rotate_entry_pin(
    entry_id: int,
    old_pin: str,
    new_pin: str
) -> bool:
    """Giải mã trong bộ nhớ bằng old_pin rồi mã hóa lại bằng PIN mới."""

    if not new_pin or len(new_pin.strip()) < 4:
        raise ValueError("PIN mới phải có ít nhất 4 ký tự.")

    if hmac.compare_digest(old_pin, new_pin):
        raise ValueError("PIN mới phải khác PIN hiện tại.")

    entry = read_decrypted_entry(entry_id, old_pin)

    if entry is None:
        return False

    plaintext = entry["secret_note"]

    # Mã hóa lại bằng hàm mã hóa hiện có.
    encrypted_payload = encrypt_secret(plaintext, new_pin)

    now = _now_iso()

    init_db()

    with get_connection() as conn:
        cur = conn.execute(
            """
            UPDATE security_vault
            SET encrypted_payload = ?, updated_at = ?
            WHERE id = ?
            """,
            (encrypted_payload, now, entry_id)
        )

        return cur.rowcount > 0