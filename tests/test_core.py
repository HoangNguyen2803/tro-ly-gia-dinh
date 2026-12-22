import gc
import shutil
import tempfile
import unittest
from pathlib import Path

from src import crud_family, db, file_io, health_emergency, security_vault


class CoreLocalAssistantTests(unittest.TestCase):
    def test_vault_rotate_pin_and_delete(self) -> None:
        eid = security_vault.add_security_entry("PIN cổng", "Ưu tiên", "2468", "1234")
        self.assertTrue(security_vault.rotate_entry_pin(eid, "1234", "5678"))
        with self.assertRaises(ValueError):
            security_vault.read_decrypted_entry(eid, "1234")
        entry = security_vault.read_decrypted_entry(eid, "5678")
        self.assertIsNotNone(entry)
        self.assertEqual(entry["secret_note"], "2468")
        self.assertTrue(security_vault.delete_security_entry(eid, "5678"))

    def test_backup_sha256_detects_single_byte_tamper(self) -> None:
        backup_info = file_io.backup_sqlite_db()
        backup_path = Path(backup_info["backup_path"])
        sha = backup_info["sha256"]
        self.assertTrue(file_io.verify_backup_sha256(backup_path, sha))

        raw = bytearray(backup_path.read_bytes())
        raw[-1] ^= 0xFF
        backup_path.write_bytes(bytes(raw))
        self.assertFalse(file_io.verify_backup_sha256(backup_path, sha))
        
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)

        self._orig_data_dir = db.DATA_DIR
        self._orig_db_path = db.DB_PATH
        self._orig_backup_dir = file_io.BACKUP_DIR
        self._orig_export_dir = file_io.EXPORT_DIR

        db.DATA_DIR = self.tmp_path / "data"
        db.DB_PATH = db.DATA_DIR / "test_assistant.db"
        file_io.BACKUP_DIR = self.tmp_path / "backups"
        file_io.EXPORT_DIR = self.tmp_path / "exports"
        db.init_db()

    def tearDown(self) -> None:
        db.DATA_DIR = self._orig_data_dir
        db.DB_PATH = self._orig_db_path
        file_io.BACKUP_DIR = self._orig_backup_dir
        file_io.EXPORT_DIR = self._orig_export_dir
        gc.collect()
        try:
            self._tmp.cleanup()
        except PermissionError:
            shutil.rmtree(self.tmp_path, ignore_errors=True)

    def test_crud_family_and_finance(self) -> None:
        tid = crud_family.add_task("Dọn nhà", "Hoàng", "Cao")
        self.assertGreater(tid, 0)
        self.assertTrue(crud_family.toggle_task_done(tid))
        tasks = crud_family.list_tasks()
        self.assertEqual(tasks[0]["is_done"], 1)

        fid = crud_family.add_finance("chi", 75000, "Mua rau")
        self.assertGreater(fid, 0)
        finance = crud_family.list_finance()
        self.assertEqual(finance[0]["amount"], 75000)

    def test_health_emergency_validation(self) -> None:
        rid = health_emergency.add_health_record("allergy", "Hải sản", "Tránh tôm cua")
        self.assertEqual(len(health_emergency.list_health_records("allergy")), 1)
        with self.assertRaises(ValueError):
            health_emergency.add_health_record("unknown", "Lỗi", "Chi tiết")
        self.assertTrue(health_emergency.delete_health_record(rid))

    def test_vault_encrypt_decrypt_and_tamper(self) -> None:
        eid = security_vault.add_security_entry("PIN nhà", "Ưu tiên", "987654", "1234")
        meta = security_vault.list_security_entries_metadata()
        self.assertNotIn("secret_note", meta[0])

        entry = security_vault.read_decrypted_entry(eid, "1234")
        self.assertIsNotNone(entry)
        self.assertEqual(entry["secret_note"], "987654")

        with self.assertRaises(ValueError):
            security_vault.read_decrypted_entry(eid, "9999")

    def test_file_io_backup_export_and_reject_invalid(self) -> None:
        backup_info = file_io.backup_sqlite_db()
        self.assertTrue(Path(backup_info["backup_path"]).exists())
        self.assertEqual(len(backup_info["sha256"]), 64)

        export_info = file_io.export_non_sensitive_json({"tasks": []})
        loaded = file_io.read_json_file(Path(export_info["export_path"]))
        self.assertEqual(loaded["storage_mode"], "local-only")

        bad_txt = self.tmp_path / "note.txt"
        bad_txt.write_text("hello", encoding="utf-8")
        with self.assertRaises(ValueError):
            file_io.read_json_file(bad_txt)


if __name__ == "__main__":
    unittest.main()