"""Synced lyrics lookup via LRCLIB with a local disk cache."""
from __future__ import annotations

import asyncio
import json
import re
import time
from pathlib import Path
from typing import Any, Callable

import httpx

from .util import parse_lrc

LogFn = Callable[[str], None]
USER_AGENT = "PulseDeck/1.0 (Windows desktop companion; local personal use)"
BASE_URL = "https://lrclib.net"


def _norm(text: str) -> str:
    text = (text or "").lower().strip()
    text = re.sub(r"[\s\-_·・,，.。!！?？'\"“”‘’()（）\[\]【】]+", "", text)
    return text


def _similar(a: str, b: str) -> float:
    from difflib import SequenceMatcher

    a, b = _norm(a), _norm(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.92
    return SequenceMatcher(None, a, b).ratio()


class LyricsService:
    def __init__(self, cache_dir: Path, log: LogFn | None = None) -> None:
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.log = log or (lambda _msg: None)
        self._client: httpx.AsyncClient | None = None
        self._memory: dict[str, tuple[float, dict]] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    async def start(self) -> None:
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(8.0, connect=5.0),
                headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
                follow_redirects=True,
            )

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None

    def _path(self, key: str) -> Path:
        return self.cache_dir / f"{key}.json"

    def _load_disk(self, key: str) -> dict | None:
        path = self._path(key)
        if not path.exists():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        fetched = float(payload.get("fetched_at") or 0)
        data = payload.get("data")
        if not isinstance(data, dict):
            return None
        if data.get("status") != "ready" and time.time() - fetched > 1800:
            return None
        data["cached"] = True
        data["fetched_at"] = int(fetched)
        return data

    def _save_disk(self, key: str, data: dict) -> None:
        payload = {"fetched_at": time.time(), "data": data}
        try:
            self._path(key).write_text(
                json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8",
            )
        except OSError as exc:
            self.log(f"写入歌词缓存失败: {exc!r}")

    def forget(self, key: str) -> None:
        self._memory.pop(key, None)
        try:
            self._path(key).unlink(missing_ok=True)
        except OSError:
            pass

    def peek(self, key: str) -> dict | None:
        if not key:
            return None
        item = self._memory.get(key)
        if item:
            return item[1]
        data = self._load_disk(key)
        if data:
            self._memory[key] = (time.time(), data)
        return data

    async def get(self, track: dict, key: str) -> dict:
        if not key or not (track.get("title") or "").strip():
            return {
                "status": "none",
                "synced": False,
                "lines": [],
                "plain": "",
                "instrumental": False,
                "message": "没有可匹配的歌曲信息",
            }
        cached = self.peek(key)
        if cached:
            return cached
        lock = self._locks.setdefault(key, asyncio.Lock())
        async with lock:
            cached = self.peek(key)
            if cached:
                return cached
            result = await self._fetch(track)
            result["cached"] = False
            result["fetched_at"] = int(time.time())
            result["track"] = {
                "title": track.get("title") or "",
                "artist": track.get("artist") or "",
                "album": track.get("album") or "",
                "duration": round(float(track.get("duration") or 0)),
            }
            self._memory[key] = (time.time(), result)
            self._save_disk(key, result)
            return result

    async def _fetch(self, track: dict) -> dict:
        if self._client is None:
            await self.start()
        assert self._client is not None
        title = (track.get("title") or "").strip()
        artist = (track.get("artist") or "").strip()
        album = (track.get("album") or "").strip()
        duration = int(round(float(track.get("duration") or 0)))

        if duration and duration < 20:
            return {"status": "none", "synced": False, "lines": [], "plain": "", "instrumental": False}

        params: dict[str, Any] = {"track_name": title}
        if artist:
            params["artist_name"] = artist
        if album:
            params["album_name"] = album
        if duration:
            params["duration"] = duration
        try:
            response = await self._client.get(f"{BASE_URL}/api/get", params=params)
            if response.status_code == 200:
                payload = response.json()
                return self._parse_payload(payload)
            if response.status_code == 404:
                return await self._search(title, artist, album, duration)
            if response.status_code == 429:
                return {
                    "status": "offline",
                    "synced": False,
                    "lines": [],
                    "plain": "",
                    "instrumental": False,
                    "message": "歌词服务请求太频繁，稍后自动重试",
                }
            self.log(f"LRCLIB /get 返回 {response.status_code}")
        except (httpx.TimeoutException, httpx.NetworkError) as exc:
            self.log(f"歌词服务暂时不可用: {type(exc).__name__}")
            return {
                "status": "offline",
                "synced": False,
                "lines": [],
                "plain": "",
                "instrumental": False,
                "message": "网络不可用，稍后自动重试",
            }
        except Exception as exc:
            self.log(f"歌词服务异常: {exc!r}")
            return {
                "status": "error",
                "synced": False,
                "lines": [],
                "plain": "",
                "instrumental": False,
                "message": "歌词服务异常",
            }
        return await self._search(title, artist, album, duration)

    async def _search(self, title: str, artist: str, album: str, duration: int) -> dict:
        assert self._client is not None
        query = " ".join(x for x in (title, artist) if x).strip()
        if not query:
            return self._none()
        try:
            response = await self._client.get(f"{BASE_URL}/api/search", params={"q": query})
            if response.status_code != 200:
                self.log(f"LRCLIB /search 返回 {response.status_code}")
                return self._none()
            rows = response.json()
        except (httpx.TimeoutException, httpx.NetworkError) as exc:
            self.log(f"歌词搜索网络失败: {type(exc).__name__}")
            return {
                "status": "offline",
                "synced": False,
                "lines": [],
                "plain": "",
                "instrumental": False,
                "message": "网络不可用，稍后自动重试",
            }
        except Exception as exc:
            self.log(f"歌词搜索异常: {exc!r}")
            return self._none()

        if not isinstance(rows, list) or not rows:
            return self._none()

        def score(row: dict) -> float:
            title_score = _similar(title, row.get("trackName") or row.get("name") or "")
            artist_score = _similar(artist, row.get("artistName") or "") if artist else 0.0
            album_score = _similar(album, row.get("albumName") or "") if album else 0.0
            row_duration = float(row.get("duration") or 0)
            duration_score = 1.0
            if duration and row_duration:
                diff = abs(row_duration - duration)
                duration_score = max(0.0, 1.0 - diff / 20.0)
            synced_bonus = 0.08 if row.get("syncedLyrics") else 0.0
            return title_score * 0.55 + artist_score * 0.25 + album_score * 0.08 + duration_score * 0.12 + synced_bonus

        best = max(rows, key=score)
        if score(best) < 0.48:
            return self._none()
        return self._parse_payload(best)

    def _parse_payload(self, payload: dict) -> dict:
        try:
            instrumentation = bool(payload.get("instrumental"))
        except Exception:
            instrumentation = False
        if instrumentation:
            return {
                "status": "ready",
                "synced": False,
                "lines": [],
                "plain": "",
                "instrumental": True,
                "message": "纯音乐 · 没有歌词",
                "matched": {
                    "title": payload.get("trackName") or payload.get("name") or "",
                    "artist": payload.get("artistName") or "",
                    "album": payload.get("albumName") or "",
                    "duration": payload.get("duration") or 0,
                },
            }
        synced_text = payload.get("syncedLyrics") or ""
        plain_text = payload.get("plainLyrics") or ""
        lines = parse_lrc(synced_text)
        if len(lines) < 2:
            lines = []
        synced = bool(lines)
        if not synced and not plain_text:
            return self._none()
        # Keep JSON small and rendering predictable.
        if len(lines) > 1200:
            lines = lines[:1200]
        plain = plain_text.strip()
        if not plain and lines:
            plain = "\n".join(row["text"] for row in lines)
        if len(plain) > 30000:
            plain = plain[:30000]
        return {
            "status": "ready",
            "synced": synced,
            "lines": lines,
            "plain": plain,
            "instrumental": False,
            "matched": {
                "title": payload.get("trackName") or payload.get("name") or "",
                "artist": payload.get("artistName") or "",
                "album": payload.get("albumName") or "",
                "duration": payload.get("duration") or 0,
            },
        }

    @staticmethod
    def _none() -> dict:
        return {
            "status": "none",
            "synced": False,
            "lines": [],
            "plain": "",
            "instrumental": False,
            "message": "没有找到这首歌的歌词",
        }
