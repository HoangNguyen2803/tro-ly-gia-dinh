
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import crud_family
import db
import file_io
import health_emergency
import security_vault

HOST = "127.0.0.1"
PORT = 8765
MAX_BODY_BYTES = 65536  # The maximum size of the request body in bytes


class LocalAssistantHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args) -> None:
        return

    def _send_json(self, status_code: int, payload: object) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "null")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))

        if length > MAX_BODY_BYTES:
            raise ValueError("Payload vượt quá giới hạn cho phép.")

        if length <= 0:
            return {}

        raw = self.rfile.read(length).decode("utf-8")
        data = json.loads(raw)

        if not isinstance(data, dict):
            raise ValueError("Payload JSON phải là object.")

        return data

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "null")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:
        path = urlparse(self.path).path

        try:
            if path == "/api/health":
                self._send_json(200, {"status": "ok", "host": HOST, "port": PORT})
            elif path == "/api/tasks":
                self._send_json(200, crud_family.list_tasks())
            elif path == "/api/finance":
                self._send_json(200, crud_family.list_finance())
            elif path == "/api/health-records":
                self._send_json(200, health_emergency.list_health_records())
            elif path == "/api/vault/meta":
                self._send_json(200, security_vault.list_security_entries_metadata())
            else:
                self._send_json(404, {"error": "Không tìm thấy endpoint."})

        except Exception as exc:
            self._send_json(500, {"error": str(exc)})

    def do_POST(self) -> None:
        path = urlparse(self.path).path

        try:
            data = self._read_json_body()

            if path == "/api/tasks":
                task_id = crud_family.add_task(
                    str(data["title"]),
                    str(data["owner"]),
                    str(data.get("priority", "Trung bình")),
                    data.get("due_date"),
                )
                self._send_json(201, {"id": task_id})

            elif path == "/api/finance":
                fin_id = crud_family.add_finance(
                    str(data["tx_type"]),
                    int(data["amount"]),
                    str(data["note"]),
                    data.get("tx_date"),
                )
                self._send_json(201, {"id": fin_id})

            elif path == "/api/health-records":
                rec_id = health_emergency.add_health_record(
                    str(data["category"]),
                    str(data["title"]),
                    str(data["detail"]),
                )
                self._send_json(201, {"id": rec_id})

            elif path == "/api/backup":
                result = file_io.backup_sqlite_db()
                self._send_json(200, result)

            elif path == "/api/vault/rotate-pin":
                entry_id = int(data["id"])
                old_pin = str(data["old_pin"])
                new_pin = str(data["new_pin"])

                if not old_pin or not new_pin:
                    raise ValueError("Thiếu old_pin hoặc new_pin.")

                rotated = security_vault.rotate_entry_pin(
                    entry_id, old_pin, new_pin
                )

                self._send_json(
                    200,
                    {"rotated": rotated, "id": entry_id}
                )

            else:
                self._send_json(404, {"error": "Không tìm thấy endpoint."})

        except (KeyError, ValueError, TypeError, json.JSONDecodeError) as exc:
            self._send_json(400, {"error": str(exc)})

        except Exception as exc:
            self._send_json(500, {"error": str(exc)})


def main() -> int:
    db.init_db()

    server = ThreadingHTTPServer((HOST, PORT), LocalAssistantHandler)

    print(f"Serving local API at http://{HOST}:{PORT} (Ctrl+C to stop)")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())