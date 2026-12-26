# حقوق المطور: الـمـطـور زيڪو الأسـطـورة♕•™
"""ملف تهيئة البيئة، قاعدة البيانات الذرية JsonDB، وطلبات HTTP / Telegram Bot API."""

import json
import os
import ssl
import threading
import urllib.error
import urllib.parse
import urllib.request
import uuid

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")
SESSIONS_DIR = os.path.join(DB_DIR, "sessions")

os.makedirs(DB_DIR, exist_ok=True)
os.makedirs(SESSIONS_DIR, exist_ok=True)

_SSL_CTX = ssl.create_default_context()
_SSL_CTX.check_hostname = False
_SSL_CTX.verify_mode = ssl.CERT_NONE


class JsonDB:
    """قاعدة بيانات JSON خفيفة وسريعة مع قفل خيوط وكتابة ذرية لمنع تلف البيانات."""

    def __init__(self, file_path: str):
        self.file = file_path
        self._lock = threading.RLock()
        self._data: dict = {}
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        self.load()

    def reload(self) -> None:
        self.load()

    def load(self) -> None:
        with self._lock:
            if os.path.exists(self.file):
                try:
                    with open(self.file, "r", encoding="utf-8") as f:
                        raw = f.read().strip()
                        decoded = json.loads(raw) if raw else {}
                        if isinstance(decoded, dict):
                            self._data = decoded
                            return
                except Exception:
                    pass
            self._data = {}

    def _save(self) -> None:
        with self._lock:
            json_str = json.dumps(self._data, ensure_ascii=False, indent=2)
            tmp_path = f"{self.file}.tmp.{os.getpid()}"
            try:
                with open(tmp_path, "w", encoding="utf-8") as f:
                    f.write(json_str)
                os.replace(tmp_path, self.file)
            except Exception:
                try:
                    with open(self.file, "w", encoding="utf-8") as f:
                        f.write(json_str)
                except Exception:
                    pass
                if os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass

    def exists(self, key: str) -> bool:
        with self._lock:
            return key in self._data

    def get(self, key: str, default=None):
        with self._lock:
            return self._data.get(key, default)

    def set(self, key: str, value) -> None:
        with self._lock:
            self._data[key] = value
            self._save()

    def delete(self, key: str) -> None:
        with self._lock:
            if key in self._data:
                del self._data[key]
                self._save()

    def keys(self, prefix: str = "") -> list:
        with self._lock:
            if not prefix:
                return list(self._data.keys())
            pref = prefix.rstrip("%")
            return [[k] for k in self._data.keys() if str(k).startswith(pref)]

    def all(self) -> dict:
        with self._lock:
            return dict(self._data)


def http_get_raw(url: str, timeout: int = 20) -> dict:
    """أداة HTTP GET عامة للاستخدام الداخلي فقط (بدون كشف أي روابط أو أخطاء حساسة)."""
    req = urllib.request.Request(
        url,
        method="GET",
        headers={"User-Agent": "Mozilla/5.0 (compatible; BotClient/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=_SSL_CTX) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return {"ok": 200 <= resp.status < 500, "code": resp.status, "body": body}
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode("utf-8", errors="replace")
        except Exception:
            body = ""
        return {"ok": 200 <= e.code < 500, "code": e.code, "body": body}
    except Exception:
        return {"ok": False, "code": 0, "body": ""}


def _build_multipart(fields: dict, files: dict):
    boundary = f"----BotBoundary{uuid.uuid4().hex}"
    chunks = []
    for key, val in fields.items():
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode("utf-8"))
        chunks.append(str(val).encode("utf-8"))
        chunks.append(b"\r\n")
    for key, (filename, file_bytes, content_type) in files.items():
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(
            f'Content-Disposition: form-data; name="{key}"; filename="{filename}"\r\n'.encode("utf-8")
        )
        chunks.append(f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"))
        chunks.append(file_bytes)
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def tg_api(token: str, method: str, params: dict = None, file_field: tuple = None) -> dict:
    """أداة إرسال طلبات Telegram Bot API باستخدام مكتبة بايثون القياسية."""
    params = params or {}
    url = f"https://api.telegram.org/bot{token}/{method}"

    try:
        if file_field is not None:
            field_name, file_path, mime_type = file_field
            with open(file_path, "rb") as f:
                file_bytes = f.read()
            filename = os.path.basename(file_path)
            body, content_type = _build_multipart(params, {field_name: (filename, file_bytes, mime_type)})
            req = urllib.request.Request(
                url, data=body, method="POST", headers={"Content-Type": content_type}
            )
        else:
            payload = json.dumps(params, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                method="POST",
                headers={"Content-Type": "application/json"},
            )

        with urllib.request.urlopen(req, timeout=35, context=_SSL_CTX) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        try:
            raw = e.read().decode("utf-8", errors="replace")
            return json.loads(raw) if raw else {}
        except Exception:
            return {}
    except Exception:
        return {}
