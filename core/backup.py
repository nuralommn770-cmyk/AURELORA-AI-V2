"""One-click offline backup and restore manager for AURELORA AI (Rule 03 / Phase 12)."""

from __future__ import annotations

import hashlib
import hmac
import io
import os
import secrets
import zipfile
from datetime import datetime, timezone
from typing import Dict, List


class BackupManager:
    """Archives and restores SQLite knowledge, memory, contacts, reminders, and models."""

    _INCLUDE_PATHS = [
        "config.json",
        "storage/knowledge",
        "storage/memory",
        "models",
    ]

    def __init__(self, base_dir: str = ".") -> None:
        self.base_dir = base_dir
        self.backup_dir = os.path.join(base_dir, "storage", "backups")
        os.makedirs(self.backup_dir, exist_ok=True)

    def create_backup(self) -> Dict[str, object]:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        zip_name = f"aurelora_backup_{stamp}.zip"
        zip_path = os.path.join(self.backup_dir, zip_name)
        count = 0

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for rel in self._INCLUDE_PATHS:
                full = os.path.join(self.base_dir, rel)
                if os.path.isfile(full):
                    zf.write(full, rel)
                    count += 1
                elif os.path.isdir(full):
                    for root, _, files in os.walk(full):
                        for fname in sorted(files):
                            fpath = os.path.join(root, fname)
                            arc = os.path.relpath(fpath, self.base_dir)
                            zf.write(fpath, arc)
                            count += 1

        return {
            "ok": True,
            "filename": zip_name,
            "path": zip_path,
            "files_backed_up": count,
            "size_bytes": os.path.getsize(zip_path),
        }

    def list_backups(self) -> List[str]:
        if not os.path.isdir(self.backup_dir):
            return []
        return sorted(f for f in os.listdir(self.backup_dir) if f.endswith(".zip"))

    def restore_backup(self, filename: str) -> Dict[str, object]:
        safe_name = os.path.basename(filename.strip())
        zip_path = os.path.join(self.backup_dir, safe_name)
        if not os.path.isfile(zip_path):
            return {"ok": False, "error": f"Backup not found: {safe_name}"}

        restored = 0
        with zipfile.ZipFile(zip_path, "r") as zf:
            for member in zf.namelist():
                if member.startswith("/") or ".." in member:
                    continue
                zf.extract(member, self.base_dir)
                restored += 1
        return {"ok": True, "filename": safe_name, "files_restored": restored}

    @staticmethod
    def _keystream(key: bytes, salt: bytes, length: int) -> bytes:
        out = bytearray()
        counter = 0
        while len(out) < length:
            block = hashlib.sha256(key + salt + counter.to_bytes(4, "big")).digest()
            out.extend(block)
            counter += 1
        return bytes(out[:length])

    def create_encrypted_backup(self, passphrase: str) -> Dict[str, object]:
        pw = passphrase.strip()
        if len(pw) < 4:
            return {"ok": False, "error": "Passphrase must be at least 4 characters."}
        buf = io.BytesIO()
        count = 0
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for rel in self._INCLUDE_PATHS:
                full = os.path.join(self.base_dir, rel)
                if os.path.isfile(full):
                    zf.write(full, rel)
                    count += 1
                elif os.path.isdir(full):
                    for root, _, files in os.walk(full):
                        for fname in sorted(files):
                            fpath = os.path.join(root, fname)
                            arc = os.path.relpath(fpath, self.base_dir)
                            zf.write(fpath, arc)
                            count += 1
        plain = buf.getvalue()
        salt = secrets.token_bytes(16)
        key = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, 100_000, dklen=32)
        ks = self._keystream(key, salt, len(plain))
        cipher = bytes(a ^ b for a, b in zip(plain, ks))
        tag = hmac.new(key, salt + cipher, hashlib.sha256).digest()

        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        fname = f"aurelora_secure_{stamp}.abak"
        out_path = os.path.join(self.backup_dir, fname)
        with open(out_path, "wb") as fh:
            fh.write(b"ABAK1" + salt + tag + cipher)
        return {"ok": True, "filename": fname, "path": out_path, "files_backed_up": count, "size_bytes": os.path.getsize(out_path)}

    def restore_encrypted_backup(self, filename: str, passphrase: str) -> Dict[str, object]:
        safe_name = os.path.basename(filename.strip())
        fpath = os.path.join(self.backup_dir, safe_name)
        if not os.path.isfile(fpath):
            return {"ok": False, "error": f"Encrypted backup not found: {safe_name}"}
        with open(fpath, "rb") as fh:
            raw = fh.read()
        if len(raw) < 53 or not raw.startswith(b"ABAK1"):
            return {"ok": False, "error": "Invalid encrypted backup format."}
        salt = raw[5:21]
        tag = raw[21:53]
        cipher = raw[53:]
        key = hashlib.pbkdf2_hmac("sha256", passphrase.strip().encode("utf-8"), salt, 100_000, dklen=32)
        expected = hmac.new(key, salt + cipher, hashlib.sha256).digest()
        if not hmac.compare_digest(tag, expected):
            return {"ok": False, "error": "Wrong passphrase or corrupted backup file."}
        ks = self._keystream(key, salt, len(cipher))
        plain = bytes(a ^ b for a, b in zip(cipher, ks))
        restored = 0
        with zipfile.ZipFile(io.BytesIO(plain), "r") as zf:
            for member in zf.namelist():
                if member.startswith("/") or ".." in member:
                    continue
                zf.extract(member, self.base_dir)
                restored += 1
        return {"ok": True, "filename": safe_name, "files_restored": restored}

    def cleanup_old_sessions(self, keep_last: int = 10) -> int:
        conv_dir = os.path.join(self.base_dir, "storage", "conversations")
        if not os.path.isdir(conv_dir):
            return 0
        files = sorted(f for f in os.listdir(conv_dir) if f.endswith(".json"))
        to_remove = files[:-max(0, keep_last)] if keep_last >= 0 else []
        removed = 0
        for fname in to_remove:
            try:
                os.remove(os.path.join(conv_dir, fname))
                removed += 1
            except OSError:
                continue
        return removed
