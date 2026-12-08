"""Windows media-session bridge (playback, timeline, controls, cover art)."""
from __future__ import annotations

import asyncio
import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from winsdk.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionManager as MediaManager,
)
from winsdk.windows.storage.streams import Buffer, DataReader, InputStreamOptions

from .util import clamp

LogFn = Callable[[str], None]


def _text(value: Any) -> str:
    return str(value).strip() if value else ""


def _source_label(source: str) -> str:
    low = (source or "").lower()
    table = {
        "spotify": "Spotify",
        "zunemusic": "Media Player",
        "media player": "Media Player",
        "qqmusic": "QQ音乐",
        "cloudmusic": "网易云音乐",
        "netease": "网易云音乐",
        "kugou": "酷狗音乐",
        "kuwo": "酷我音乐",
        "foobar": "foobar2000",
        "vlc": "VLC",
        "potplayer": "PotPlayer",
        "chrome": "Chrome",
        "msedge": "Edge",
        "firefox": "Firefox",
        "music.ui": "Groove",
        "aimp": "AIMP",
    }
    for needle, label in table.items():
        if needle in low:
            return label
    if "!" in source:
        source = source.split("!")[-1]
    if "\\" in source:
        source = source.split("\\")[-1]
    return source or "播放器"


def _track_key(title: str, artist: str, album: str, duration: float) -> str:
    raw = f"{title}\x1f{artist}\x1f{album}\x1f{round(duration)}".encode("utf-8")
    return hashlib.sha1(raw).hexdigest()[:20]


class MediaController:
    def __init__(self, art_dir: Path, log: LogFn | None = None) -> None:
        self.art_dir = art_dir
        self.art_dir.mkdir(parents=True, exist_ok=True)
        self.log = log or (lambda _msg: None)
        self._manager: MediaManager | None = None
        self._manager_failed_at = 0.0
        self._last_source = ""
        self._cached_props: dict[str, str] = {"title": "", "artist": "", "album": ""}
        self._art_track_key = ""
        self._art_key: str | None = None
        self._art_attempted = ""
        self._art_loading_key = ""
        self._art_tasks: set[asyncio.Task] = set()
        self._cover_bytes: dict[str, tuple[bytes, str]] = {}
        self._prune_art()

    # ----------------------------------------------------------------- manager
    async def start(self) -> None:
        await self._ensure_manager()

    async def _ensure_manager(self) -> MediaManager | None:
        if self._manager is not None:
            return self._manager
        if time.monotonic() - self._manager_failed_at < 8:
            return None
        try:
            self._manager = await MediaManager.request_async()
            self.log("媒体会话管理器已就绪")
        except Exception as exc:
            self._manager_failed_at = time.monotonic()
            self.log(f"媒体会话管理器初始化失败: {exc!r}")
            self._manager = None
        return self._manager

    def _pick_session(self, sessions: list) -> Any:
        if not sessions:
            return None
        playing = []
        for session in sessions:
            try:
                if int(session.get_playback_info().playback_status) == 4:
                    playing.append(session)
            except Exception:
                continue
        if playing:
            if self._last_source:
                for session in playing:
                    if session.source_app_user_model_id == self._last_source:
                        return session
            return playing[0]
        if self._last_source:
            for session in sessions:
                if session.source_app_user_model_id == self._last_source:
                    return session
        try:
            current = self._manager.get_current_session() if self._manager else None
            if current:
                return current
        except Exception:
            pass
        return sessions[0]

    async def _session(self) -> Any:
        manager = await self._ensure_manager()
        if not manager:
            return None
        try:
            sessions = list(manager.get_sessions())
        except Exception as exc:
            self.log(f"枚举媒体会话失败: {exc!r}")
            self._manager = None
            return None
        session = self._pick_session(sessions)
        if session is not None:
            self._last_source = session.source_app_user_model_id
        return session

    # -------------------------------------------------------------------- art
    def _prune_art(self) -> None:
        try:
            files = sorted(
                [p for p in self.art_dir.iterdir() if p.is_file() and p.name != "demo.png"],
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            for old in files[120:]:
                try:
                    old.unlink()
                except OSError:
                    pass
        except OSError:
            pass

    def _detect_image(self, data: bytes) -> str:
        if data.startswith(b"\xff\xd8\xff"):
            return "jpg"
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            return "png"
        if data.startswith(b"GIF8"):
            return "gif"
        if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
            return "webp"
        return "img"

    async def _read_thumbnail(self, session: Any, key: str) -> None:
        self._art_attempted = key
        if self._art_track_key == key and self._art_key:
            return
        self._art_track_key = key
        self._art_key = None
        try:
            props = await asyncio.wait_for(session.try_get_media_properties_async(), timeout=3.0)
            thumb = props.thumbnail
            if thumb is None:
                return
            stream = await asyncio.wait_for(thumb.open_read_async(), timeout=4.0)
            size = int(stream.size)
            if size <= 0 or size > 12 * 1024 * 1024:
                return
            buffer = Buffer(size)
            await asyncio.wait_for(
                stream.read_async(buffer, size, InputStreamOptions.NONE), timeout=5.0
            )
            reader = DataReader.from_buffer(buffer)
            data = bytearray(reader.unconsumed_buffer_length)
            reader.read_bytes(data)
            if not data:
                return
            ext = self._detect_image(bytes(data))
            path = self.art_dir / f"{key}.{ext}"
            path.write_bytes(bytes(data))
            self._cover_bytes[key] = (bytes(data), f"image/{'jpeg' if ext == 'jpg' else ext}")
            self._art_key = key
            self.log(f"已缓存专辑封面 {len(data) // 1024} KB")
        except Exception as exc:
            self.log(f"读取专辑封面失败: {exc!r}")

    def art_response(self, key: str) -> tuple[bytes, str] | None:
        if not key or not all(c in "0123456789abcdef" for c in key.lower()):
            return None
        if key in self._cover_bytes:
            return self._cover_bytes[key]
        for path in self.art_dir.glob(f"{key}.*"):
            try:
                data = path.read_bytes()
                ext = path.suffix.lower().lstrip(".") or "img"
                mime = "image/jpeg" if ext in {"jpg", "jpeg"} else f"image/{ext}"
                self._cover_bytes[key] = (data, mime)
                return data, mime
            except OSError:
                return None
        return None

    # ------------------------------------------------------------------- state
    @staticmethod
    def empty_state() -> dict[str, Any]:
        return {
            "active": False,
            "playing": False,
            "title": "",
            "artist": "",
            "album": "",
            "source": "",
            "source_label": "",
            "position": 0.0,
            "duration": 0.0,
            "key": "",
            "art": None,
            "can_play": False,
            "can_pause": False,
            "can_next": False,
            "can_prev": False,
            "can_seek": False,
            "audio": "",
        }

    def reset(self) -> None:
        self._manager = None
        self._last_source = ""
        self._cached_props = {"title": "", "artist": "", "album": ""}
        self._art_track_key = ""
        self._art_key = None
        self._art_attempted = ""
        self._art_loading_key = ""

    async def _read_thumbnail_task(self, session: Any, key: str) -> None:
        try:
            await self._read_thumbnail(session, key)
        finally:
            if self._art_loading_key == key:
                self._art_loading_key = ""

    async def snapshot(self) -> dict[str, Any]:
        empty = self.empty_state()
        session = await self._session()
        if session is None:
            self._cached_props = {"title": "", "artist": "", "album": ""}
            return empty

        source = session.source_app_user_model_id or ""
        try:
            props = await asyncio.wait_for(session.try_get_media_properties_async(), timeout=2.5)
            title = _text(props.title)
            artist = _text(props.artist)
            album = _text(props.album_title)
            if title or artist:
                self._cached_props = {"title": title, "artist": artist, "album": album}
        except Exception:
            title = self._cached_props["title"]
            artist = self._cached_props["artist"]
            album = self._cached_props["album"]

        playback = session.get_playback_info()
        status = int(playback.playback_status)
        playing = status == 4
        controls = playback.controls

        timeline = session.get_timeline_properties()
        duration = max(0.0, timeline.end_time.total_seconds())
        position = max(0.0, timeline.position.total_seconds())
        if playing:
            updated = timeline.last_updated_time
            if updated is not None:
                if updated.tzinfo is None:
                    updated = updated.replace(tzinfo=timezone.utc)
                age = (datetime.now(timezone.utc) - updated).total_seconds()
                if 0 <= age < 3600:
                    position += age
        if duration:
            position = clamp(position, 0.0, max(0.0, duration - 0.05))

        key = _track_key(title, artist, album, duration)
        if key != self._art_attempted and key != self._art_loading_key and (title or artist):
            self._art_loading_key = key
            task = asyncio.create_task(self._read_thumbnail_task(session, key))
            self._art_tasks.add(task)
            task.add_done_callback(self._art_tasks.discard)
        art = self._art_key if self._art_key == key else None

        def enabled(name: str) -> bool:
            try:
                return bool(getattr(controls, name))
            except Exception:
                return False

        return {
            "active": bool(title or artist),
            "playing": playing,
            "title": title,
            "artist": artist,
            "album": album,
            "source": source,
            "source_label": _source_label(source),
            "position": round(position, 2),
            "duration": round(duration, 2),
            "key": key if (title or artist) else "",
            "art": art,
            "can_play": enabled("is_play_enabled"),
            "can_pause": enabled("is_pause_enabled"),
            "can_next": enabled("is_next_enabled"),
            "can_prev": enabled("is_previous_enabled"),
            "can_seek": bool(duration),
            "audio": "",
        }

    async def artwork(self, key: str) -> tuple[bytes, str] | None:
        """Resolve art for a track key, reading it from the live session if needed."""
        if not key:
            return None
        found = self.art_response(key)
        if found:
            return found
        if key == self._art_attempted:
            return None
        session = await self._session()
        if session is None:
            return None
        await self._read_thumbnail(session, key)
        return self.art_response(key)

    async def command(self, action: str, value: Any = None) -> dict[str, Any]:
        session = await self._session()
        if session is None:
            return {"ok": False, "error": "没有正在播放的媒体"}
        action = (action or "").lower()
        try:
            result: bool | None = None
            if action == "play":
                result = await session.try_play_async()
            elif action == "pause":
                result = await session.try_pause_async()
            elif action == "toggle":
                result = await session.try_toggle_play_pause_async()
            elif action == "next":
                result = await session.try_skip_next_async()
            elif action == "previous":
                result = await session.try_skip_previous_async()
            elif action == "seek":
                try:
                    seconds = float(value)
                except (TypeError, ValueError):
                    return {"ok": False, "error": "无效的进度"}
                timeline = session.get_timeline_properties()
                duration = max(0.0, timeline.end_time.total_seconds())
                seconds = clamp(seconds, 0.0, duration if duration else seconds)
                # winsdk projects WinRT TimeSpan as 100-nanosecond ticks (int).
                result = await session.try_change_playback_position_async(
                    int(round(seconds * 10_000_000))
                )
            else:
                return {"ok": False, "error": f"未知操作 {action}"}
            return {"ok": bool(result) if result is not None else True, "action": action}
        except Exception as exc:
            self.log(f"媒体操作失败 {action}: {exc!r}")
            return {"ok": False, "error": str(exc)}
