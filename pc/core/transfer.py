"""Persistent WeChat-style transfer-assistant history for PulseDeck.

Messages and files live under data/transfer/. Files are only served through
message-id based API routes, never by exposing the storage path.
"""
from __future__ import annotations

import json
import shutil
import time
import uuid
from pathlib import Path
from threading import Lock
from typing import Any

from core.util import safe_filename


class TransferStore:
    MAX_MESSAGES = 300

    def __init__(self, root: Path) -> None:
        self.root = root
        self.files_dir = root / "files"
        self.root.mkdir(parents=True, exist_ok=True)
        self.files_dir.mkdir(parents=True, exist_ok=True)
        self.state_path = root / "state.json"
        self._lock = Lock()
        self._messages: list[dict[str, Any]] = self._load()

    def _load(self) -> list[dict[str, Any]]:
        try:
            raw = json.loads(self.state_path.read_text(encoding="utf-8"))
        except Exception:
            return []
        if not isinstance(raw, list):
            return []
        out: list[dict[str, Any]] = []
        for item in raw:
            if not isinstance(item, dict):
                continue
            kind = item.get("kind")
            mid = str(item.get("id") or "")
            if not mid or kind not in {"text", "file"}:
                continue
            out.append(item)
        return out[-self.MAX_MESSAGES :]

    def _save(self) -> None:
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(self._messages, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        tmp.replace(self.state_path)

    @staticmethod
    def public(item: dict[str, Any]) -> dict[str, Any]:
        message = {
            "id": item["id"],
            "kind": item["kind"],
            "sender": item.get("sender", "pc"),
            "sender_name": item.get("sender_name", ""),
            "sender_id": item.get("sender_id", ""),
            "ts": item.get("ts", 0),
        }
        if item["kind"] == "text":
            message["text"] = item.get("text", "")
        else:
            file_info = item.get("file") or {}
            message["file"] = {
                "name": file_info.get("name", "file"),
                "size": int(file_info.get("size", 0)),
                "mime": file_info.get("mime", "application/octet-stream"),
            }
        return message

    def messages(self, limit: int = 200) -> list[dict[str, Any]]:
        with self._lock:
            items = self._messages[-max(1, min(limit, self.MAX_MESSAGES)) :]
            return [self.public(item) for item in items]

    def _new_id(self) -> str:
        return "m" + format(int(time.time() * 1000), "x") + uuid.uuid4().hex[:8]

    def _append(self, message: dict[str, Any]) -> dict[str, Any]:
        self._messages.append(message)
        removed = self._messages[: -self.MAX_MESSAGES]
        if removed:
            self._messages = self._messages[-self.MAX_MESSAGES :]
            for old in removed:
                self._delete_old_file(old)
        self._save()
        return message

    def _delete_old_file(self, message: dict[str, Any]) -> None:
        if message.get("kind") != "file":
            return
        stored = (message.get("file") or {}).get("stored")
        if not stored:
            return
        try:
            (self.files_dir / Path(stored).name).unlink(missing_ok=True)
        except OSError:
            pass

    def add_text(
        self,
        sender: str,
        text: str,
        sender_name: str = "",
        sender_id: str = "",
    ) -> dict[str, Any]:
        clean = text.strip()
        if not clean:
            raise ValueError("empty text")
        message = {
            "id": self._new_id(),
            "kind": "text",
            "sender": sender if sender in {"pc", "phone"} else "pc",
            "sender_name": (sender_name or ("电脑" if sender == "pc" else "手机"))[:40],
            "sender_id": sender_id[:64],
            "text": clean[:4000],
            "ts": int(time.time() * 1000),
        }
        with self._lock:
            self._append(message)
        return self.public(message)

    def add_file(
        self,
        sender: str,
        original_name: str,
        temp_path: Path,
        size: int,
        mime: str,
        sender_name: str = "",
        sender_id: str = "",
    ) -> dict[str, Any]:
        now = int(time.time() * 1000)
        mid = self._new_id()
        display_name = safe_filename(original_name, "file.bin")[:160]
        stored = f"{mid}_{display_name}"[:200]
        dest = self.files_dir / stored
        shutil.move(str(temp_path), str(dest))
        message = {
            "id": mid,
            "kind": "file",
            "sender": sender if sender in {"pc", "phone"} else "pc",
            "sender_name": (sender_name or ("电脑" if sender == "pc" else "手机"))[:40],
            "sender_id": sender_id[:64],
            "ts": now,
            "file": {
                "name": display_name,
                "size": int(size),
                "mime": mime or "application/octet-stream",
                "stored": stored,
            },
        }
        with self._lock:
            self._append(message)
        return self.public(message)

    def file(self, message_id: str) -> tuple[Path, dict[str, Any]] | None:
        safe_id = str(message_id or "")
        with self._lock:
            for item in reversed(self._messages):
                if item.get("id") != safe_id or item.get("kind") != "file":
                    continue
                file_info = item.get("file") or {}
                stored = Path(str(file_info.get("stored") or "")).name
                if not stored:
                    return None
                path = (self.files_dir / stored).resolve()
                if path.parent != self.files_dir.resolve() or not path.is_file():
                    return None
                return path, {"name": file_info.get("name"), "mime": file_info.get("mime")}
        return None
