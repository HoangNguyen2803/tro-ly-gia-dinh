
import argparse
import json
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import crud_family
import db
import file_io
import health_emergency
import security_vault


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="assistant-cli",
        description="CLI cục bộ cho Trợ Lý Gia Đình & Bảo Mật Cá Nhân (SQLite offline)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # 1. Khởi tạo DB
    sub.add_parser("init-db", help="Khởi tạo cơ sở dữ liệu SQLite cục bộ")

    # 2. Việc gia đình
    p_task_add = sub.add_parser("task-add", help="Thêm đầu việc gia đình")
    p_task_add.add_argument("--title", required=True)
    p_task_add.add_argument("--owner", required=True)
    p_task_add.add_argument("--priority", default="Trung bình")
    p_task_add.add_argument("--due-date", default=None)

    sub.add_parser("task-list", help="Liệt kê đầu việc gia đình")

    p_task_toggle = sub.add_parser(
        "task-toggle",
        help="Đổi trạng thái hoàn thành đầu việc"
    )
    p_task_toggle.add_argument("--id", type=int, required=True)

    # 3. Thu / Chi
    p_fin_add = sub.add_parser(
        "finance-add",
        help="Ghi nhận khoản thu hoặc chi"
    )
    p_fin_add.add_argument("--type", choices=["thu", "chi"], required=True)
    p_fin_add.add_argument("--amount", type=int, required=True)
    p_fin_add.add_argument("--note", required=True)
    p_fin_add.add_argument("--date", default=None)

    sub.add_parser("finance-list", help="Liệt kê các khoản thu/chi")

    # 4. Sổ tay sức khỏe & khẩn cấp
    p_health_add = sub.add_parser(
        "health-add",
        help="Thêm bản ghi sức khỏe/khẩn cấp"
    )
    p_health_add.add_argument(
        "--category",
        choices=health_emergency.VALID_CATEGORIES,
        required=True
    )
    p_health_add.add_argument("--title", required=True)
    p_health_add.add_argument("--detail", required=True)

    p_health_list = sub.add_parser(
        "health-list",
        help="Liệt kê bản ghi sức khỏe/khẩn cấp"
    )
    p_health_list.add_argument(
        "--category",
        choices=health_emergency.VALID_CATEGORIES,
        default=None
    )

    # 5. Vault bảo mật (mã hóa/giải mã)
    p_vault_add = sub.add_parser(
        "vault-add",
        help="Mã hóa và lưu ghi chú bảo mật"
    )
    p_vault_add.add_argument("--title", required=True)
    p_vault_add.add_argument("--level", default="Ưu tiên xử lý")
    p_vault_add.add_argument("--secret", required=True)
    p_vault_add.add_argument("--pin", required=True)

    sub.add_parser(
        "vault-list",
        help="Liệt kê metadata vault (không giải mã)"
    )

    p_vault_read = sub.add_parser(
        "vault-read",
        help="Giải mã xem một mục vault theo id"
    )
    p_vault_read.add_argument("--id", type=int, required=True)
    p_vault_read.add_argument("--pin", required=True)

    # 5.1. Xóa mục vault
    p_vault_del = sub.add_parser(
        "vault-delete",
        help="Xóa mục vault sau khi xác thực PIN"
    )
    p_vault_del.add_argument("--id", type=int, required=True)
    p_vault_del.add_argument("--pin", required=True)

    # 5.2. Đổi PIN vault
    p_vault_rot = sub.add_parser(
        "vault-rotate-pin",
        help="Đổi PIN và mã hóa lại mục vault"
    )
    p_vault_rot.add_argument("--id", type=int, required=True)
    p_vault_rot.add_argument("--old-pin", required=True)
    p_vault_rot.add_argument("--new-pin", required=True)

    # 6. Sao lưu & xuất JSON
    sub.add_parser(
        "backup",
        help="Sao lưu SQLite cục bộ kèm SHA-256"
    )

    # 6.1. Kiểm tra tính toàn vẹn bản sao lưu
    p_verify = sub.add_parser(
        "verify-backup",
        help="Kiểm tra toàn vẹn SHA-256 của bản sao lưu"
    )
    p_verify.add_argument("--file", required=True)
    p_verify.add_argument("--sha256", required=True)

    p_export = sub.add_parser(
        "export-json",
        help="Xuất dữ liệu gia đình không nhạy cảm ra JSON"
    )
    p_export.add_argument("--prefix", default="family_export")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "init-db":
            db.init_db()
            print(json.dumps({
                "status": "ok",
                "db_path": str(db.DB_PATH)
            }, ensure_ascii=False))

        elif args.command == "task-add":
            task_id = crud_family.add_task(
                args.title,
                args.owner,
                args.priority,
                args.due_date
            )
            print(json.dumps({"id": task_id}, ensure_ascii=False))

        elif args.command == "task-list":
            print(json.dumps(
                crud_family.list_tasks(),
                ensure_ascii=False,
                indent=2
            ))

        elif args.command == "task-toggle":
            ok = crud_family.toggle_task_done(args.id)
            print(json.dumps({
                "updated": ok,
                "id": args.id
            }, ensure_ascii=False))

        elif args.command == "finance-add":
            fid = crud_family.add_finance(
                args.type,
                args.amount,
                args.note,
                args.date
            )
            print(json.dumps({"id": fid}, ensure_ascii=False))

        elif args.command == "finance-list":
            print(json.dumps(
                crud_family.list_finance(),
                ensure_ascii=False,
                indent=2
            ))

        elif args.command == "health-add":
            rid = health_emergency.add_health_record(
                args.category,
                args.title,
                args.detail
            )
            print(json.dumps({"id": rid}, ensure_ascii=False))

        elif args.command == "health-list":
            print(json.dumps(
                health_emergency.list_health_records(args.category),
                ensure_ascii=False,
                indent=2
            ))

        elif args.command == "vault-add":
            eid = security_vault.add_security_entry(
                args.title,
                args.level,
                args.secret,
                args.pin
            )
            print(json.dumps({"id": eid}, ensure_ascii=False))

        elif args.command == "vault-list":
            print(json.dumps(
                security_vault.list_security_entries_metadata(),
                ensure_ascii=False,
                indent=2
            ))

        elif args.command == "vault-read":
            entry = security_vault.read_decrypted_entry(
                args.id,
                args.pin
            )
            print(json.dumps(
                entry,
                ensure_ascii=False,
                indent=2
            ))

        elif args.command == "vault-delete":
            deleted = security_vault.delete_security_entry(
                args.id,
                args.pin
            )
            print(json.dumps({
                "deleted": deleted,
                "id": args.id
            }, ensure_ascii=False))

        elif args.command == "vault-rotate-pin":
            rotated = security_vault.rotate_security_entry_pin(
                args.id,
                args.old_pin,
                args.new_pin
            )
            print(json.dumps({
                "rotated": rotated,
                "id": args.id
            }, ensure_ascii=False))

        elif args.command == "backup":
            print(json.dumps(
                file_io.backup_sqlite_db(),
                ensure_ascii=False,
                indent=2
            ))

        
        elif args.command == "vault-delete":
            ok = security_vault.delete_security_entry(
                args.id,
                args.pin
            )
            print(json.dumps({
                "deleted": ok,
                "id": args.id
            }, ensure_ascii=False))

        elif args.command == "vault-rotate-pin":
            ok = security_vault.rotate_entry_pin(
                args.id,
                args.old_pin,
                args.new_pin
            )
            print(json.dumps({
                "rotated": ok,
                "id": args.id
            }, ensure_ascii=False))

        elif args.command == "verify-backup":
            valid = file_io.verify_backup_sha256(
                Path(args.file),
                args.sha256
            )
            print(json.dumps({
                "valid": valid,
                "file": args.file
            }, ensure_ascii=False))

        elif args.command == "export-json":
            payload = {
                "tasks": crud_family.list_tasks(),
                "finance": crud_family.list_finance(),
                "health_emergency": health_emergency.list_health_records(),
            }
            print(json.dumps(
                file_io.export_non_sensitive_json(
                    payload,
                    args.prefix
                ),
                ensure_ascii=False,
                indent=2
            ))

        return 0

    except Exception as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())