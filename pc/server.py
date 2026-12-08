"""PulseDeck PC agent: serves phone UI data over a loopback WebSocket.

USB transport is provided by `adb reverse tcp:18765 tcp:18765`, so the phone's
WebView can reach this server at 127.0.0.1:18765 without Wi-Fi or firewall rules.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import mimetypes
import os
import sys
import time
import uuid
import webbrowser
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.request import urlopen

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

os.environ.setdefault("OTEL_SDK_DISABLED", "true")

import uvicorn
from fastapi import FastAPI, File, Form, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from core import APP_NAME, APP_VERSION
from core.adb_bridge import AdbBridge
from core.demo import DemoMedia, DemoMetrics
from core.lyrics import LyricsService
from core.icons import IconCache
from core.launcher import DemoLauncher, LauncherManager
from core.media import MediaController
from core.screenshot import ScreenshotService, ensure_dpi_aware
from core.spectrum import SpectrumAnalyzer, demo_bins
from core.taskbar import DemoTaskbar, Taskbar
from core.transfer import TransferStore
from core.metrics import MetricsCollector
from core.util import human_bytes, now_ms, safe_filename, unique_path
from core.win_system import VolumeController, WindowsSystem

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"
DATA_DIR = ROOT / "data"
ART_DIR = DATA_DIR / "art"
LYRICS_DIR = DATA_DIR / "lyrics"
UPLOAD_DIR = DATA_DIR / "uploads"
SHARE_DIR = DATA_DIR / "share"
TRANSFER_DIR = DATA_DIR / "transfer"
TRANSFER_TMP = TRANSFER_DIR / "tmp"
SCREENS_DIR = DATA_DIR / "screens"
DEFAULT_PORT = 18765
MAX_UPLOAD = 2 * 1024**3
ALLOWED_MEDIA_ACTIONS = {"play", "pause", "toggle", "next", "previous", "seek"}


def log(message: str) -> None:
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}", flush=True)


def _allowed_origins(port: int) -> set[str]:
    return {
        "null",
        "file://",
        f"http://127.0.0.1:{port}",
        f"http://localhost:{port}",
    }


@dataclass(eq=False)
class Client:
    websocket: WebSocket
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    label: str = "phone"
    id: str = ""


@dataclass
class Runtime:
    port: int
    demo: bool
    metrics: Any
    media: Any
    lyrics: LyricsService | None
    volume: VolumeController
    system: WindowsSystem
    adb: AdbBridge | None
    clients: set[Client] = field(default_factory=set)
    started_at: float = field(default_factory=time.time)
    last_state: dict | None = None
    lyrics_key: str = ""
    lyrics_data: dict | None = None
    lyrics_status: str = "none"
    lyrics_task: asyncio.Task | None = None
    last_lyrics_sent_key: str = ""
    phone_seen_at: float = 0.0
    spectrum: Any | None = None
    last_spectrum: list[float] | None = None
    transfer: Any | None = None
    taskbar: Any | None = None
    launcher: Any | None = None
    icons: Any | None = None
    screenshot: ScreenshotService | None = None

    def lyrics_payload(self) -> dict | None:
        if self.lyrics_data is None:
            return None
        return {
            "type": "lyrics",
            "key": self.lyrics_key,
            "data": self.lyrics_data,
        }


async def send_payload(client: Client, payload: dict) -> bool:
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    try:
        async with client.lock:
            await client.websocket.send_text(raw)
        return True
    except Exception:
        return False


async def broadcast(runtime: Runtime, payload: dict) -> None:
    if not runtime.clients:
        return
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    dead: list[Client] = []
    for client in list(runtime.clients):
        try:
            async with client.lock:
                await client.websocket.send_text(raw)
        except Exception:
            dead.append(client)
    for client in dead:
        runtime.clients.discard(client)


def _lyrics_status_from_data(data: dict | None) -> str:
    if not data:
        return "loading"
    status = data.get("status")
    if status == "ready":
        return "ready"
    if status in {"none", "offline", "error"}:
        return str(status)
    return "none"


def _media_lyrics_meta(runtime: Runtime, key: str) -> dict:
    if not key:
        return {"status": "none", "synced": False}
    data = runtime.lyrics_data if runtime.lyrics_key == key else None
    return {
        "status": runtime.lyrics_status if runtime.lyrics_key == key else "loading",
        "synced": bool(data and data.get("synced")),
        "instrumental": bool(data and data.get("instrumental")),
    }


async def build_state(runtime: Runtime) -> dict:
    stats = runtime.metrics.sample()
    try:
        media = await runtime.media.snapshot()
    except Exception as exc:
        log(f"媒体状态读取失败，已重置媒体管理器: {exc!r}")
        try:
            runtime.media.reset()
        except Exception:
            pass
        media = runtime.media.empty_state()
    media["lyrics"] = _media_lyrics_meta(runtime, media.get("key") or "")
    volume = {"level": 64, "muted": False, "available": False}
    usb = {
        "available": False,
        "connected": False,
        "authorized": False,
        "status": "demo" if runtime.demo else "disabled",
        "serial": "",
        "model": "演示设备" if runtime.demo else "",
        "reverse": False,
        "app_installed": True if runtime.demo else False,
        "multiple": False,
        "last_error": "",
    }
    if not runtime.demo:
        try:
            volume = runtime.volume.snapshot()
        except Exception as exc:
            log(f"读取音量失败: {exc!r}")
        if runtime.adb:
            usb = runtime.adb.state()
    else:
        volume = {"level": 64, "muted": False, "available": True}
    return {
        "now": now_ms(),
        "server": {
            "app": APP_NAME,
            "version": APP_VERSION,
            "port": runtime.port,
            "started": int(runtime.started_at * 1000),
            "uptime": int(time.time() - runtime.started_at),
            "demo": runtime.demo,
            "phone_seen": runtime.phone_seen_at > 0,
        },
        "demo": runtime.demo,
        "host": stats.get("host", {}),
        "cpu": stats.get("cpu", {}),
        "memory": stats.get("memory", {}),
        "disk": stats.get("disk", {}),
        "net": stats.get("net", {}),
        "gpu": stats.get("gpu"),
        "battery": stats.get("battery"),
        "temps": stats.get("temps", []),
        "processes": stats.get("processes", {}),
        "history": stats.get("history", {}),
        "media": media,
        "volume": volume,
        "usb": usb,
        "windows": runtime.taskbar.snapshot() if runtime.taskbar is not None else [],
        "devices": [
            {
                "id": client.id,
                "label": client.label,
            }
            for client in runtime.clients
            if not client.label.startswith("浏览器预览")
        ],
    }


async def _fetch_lyrics(runtime: Runtime, key: str, track: dict) -> None:
    assert runtime.lyrics is not None
    try:
        data = await runtime.lyrics.get(track, key)
    except Exception as exc:
        log(f"获取歌词失败: {exc!r}")
        data = {
            "status": "error",
            "synced": False,
            "lines": [],
            "plain": "",
            "instrumental": False,
            "message": "歌词加载失败",
        }
    if runtime.lyrics_key != key:
        return
    runtime.lyrics_data = data
    runtime.lyrics_status = _lyrics_status_from_data(data)
    if data.get("status") == "ready":
        log(f"歌词已就绪 · {data.get('matched', {}).get('title') or track.get('title', '')}")
    elif data.get("status") in {"none", "offline", "error"}:
        log(f"歌词不可用 · {data.get('message') or data.get('status')}")
    payload = runtime.lyrics_payload()
    if payload:
        await broadcast(runtime, payload)


async def _sync_lyrics(runtime: Runtime, media: dict) -> None:
    key = media.get("key") or ""
    if key == runtime.lyrics_key:
        return
    runtime.lyrics_key = key
    runtime.lyrics_data = None
    runtime.lyrics_status = "none" if not key else "loading"
    runtime.last_lyrics_sent_key = ""
    if not key:
        return
    if runtime.demo:
        assert isinstance(runtime.media, DemoMedia)
        runtime.lyrics_data = runtime.media.lyrics()
        runtime.lyrics_status = "ready"
        await broadcast(runtime, runtime.lyrics_payload())
        return
    assert runtime.lyrics is not None
    cached = runtime.lyrics.peek(key)
    if cached:
        runtime.lyrics_data = cached
        runtime.lyrics_status = _lyrics_status_from_data(cached)
        await broadcast(runtime, runtime.lyrics_payload())
        return
    track = {
        "title": media.get("title", ""),
        "artist": media.get("artist", ""),
        "album": media.get("album", ""),
        "duration": media.get("duration", 0),
    }
    if runtime.lyrics_task and not runtime.lyrics_task.done():
        runtime.lyrics_task.cancel()
    runtime.lyrics_task = asyncio.create_task(_fetch_lyrics(runtime, key, track))


async def state_loop(runtime: Runtime) -> None:
    next_tick = time.monotonic()
    while True:
        try:
            state = await build_state(runtime)
            runtime.last_state = state
            if runtime.clients:
                await broadcast(runtime, {"type": "state", "state": state})
            await _sync_lyrics(runtime, state.get("media", {}))
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            log(f"状态采集异常: {exc!r}")
        next_tick += 1.0
        delay = next_tick - time.monotonic()
        if delay < -2:
            next_tick = time.monotonic()
            delay = 1.0
        await asyncio.sleep(max(0.05, delay))


async def adb_loop(runtime: Runtime) -> None:
    assert runtime.adb is not None
    while True:
        try:
            await runtime.adb.tick()
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            log(f"ADB 检测异常: {exc!r}")
        await asyncio.sleep(0.8)


async def push_transfer_message(runtime: Runtime, message: dict[str, Any]) -> None:
    payload = {"type": "transfer", "message": message}
    for client in list(runtime.clients):
        if not await send_payload(client, payload):
            runtime.clients.discard(client)


async def spectrum_loop(runtime: Runtime) -> None:
    """Push 20 fps spectrum frames; audio is analysed locally and never stored."""
    while True:
        try:
            if runtime.demo:
                bins = demo_bins(time.monotonic())
            elif runtime.spectrum is not None:
                bins = runtime.spectrum.latest()
            else:
                bins = [0.0] * 32
            runtime.last_spectrum = bins
            if runtime.clients:
                await broadcast(
                    runtime,
                    {"type": "spectrum", "bins": bins, "ts": int(time.time() * 1000)},
                )
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            log(f"频谱推送异常: {exc!r}")
        await asyncio.sleep(0.05)


def _origin_ok(origin: str | None, port: int) -> bool:
    if not origin:
        return True
    return origin in _allowed_origins(port)


def _client_label(websocket: WebSocket) -> str:
    ua = websocket.headers.get("user-agent", "")
    if "PulseDeck" in ua or "wv" in ua.lower() or "Android" in ua:
        return "PulseDeck App"
    return "浏览器预览"


async def handle_command(runtime: Runtime, action: str, payload: dict) -> dict:
    action = (action or "").strip()
    request_id = payload.get("requestId")
    base: dict[str, Any] = {"type": "ack", "requestId": request_id, "action": action}

    def reply(ok: bool, message: str = "", data: Any = None) -> dict:
        base.update({"ok": ok, "message": message})
        if data is not None:
            base["data"] = data
        return base

    if action == "ping":
        return reply(True, "pong", {"now": now_ms()})
    if action == "hello":
        return reply(
            True,
            "已连接",
            {
                "app": APP_NAME,
                "version": APP_VERSION,
                "demo": runtime.demo,
                "port": runtime.port,
            },
        )
    if action in {"media", "media_command"}:
        command = str(payload.get("command") or payload.get("value") or "").lower()
        if command not in ALLOWED_MEDIA_ACTIONS:
            return reply(False, "不支持的媒体操作")
        value = payload.get("position") if command == "seek" else payload.get("value")
        result = await runtime.media.command(command, value)
        return reply(bool(result.get("ok")), result.get("error") or "已发送", result)
    if action == "volume":
        if runtime.demo:
            return reply(False, "演示模式不修改系统音量")
        result = runtime.volume.set_level(float(payload.get("value") or 0))
        return reply(bool(result.get("ok")), result.get("error") or "", result)
    if action == "mute":
        if runtime.demo:
            return reply(False, "演示模式不修改系统音量")
        result = runtime.volume.set_mute(bool(payload.get("value")))
        return reply(bool(result.get("ok")), result.get("error") or "", result)
    if action == "clipboard_get":
        if runtime.demo:
            return reply(True, "", {"text": "这是演示模式下的电脑剪贴板。\n连接真机后会读取 Windows 剪贴板内容。"})
        text = await asyncio.to_thread(runtime.system.get_clipboard)
        return reply(True, "已读取电脑剪贴板", {"text": text})
    if action == "clipboard_set":
        if runtime.demo:
            return reply(False, "演示模式不写入电脑剪贴板")
        text = str(payload.get("text") or "")
        if len(text) > 500_000:
            return reply(False, "文本太长（上限 50 万字符）")
        ok = await asyncio.to_thread(runtime.system.set_clipboard, text)
        return reply(ok, "已写入电脑剪贴板" if ok else "写入剪贴板失败")
    if action == "lock":
        if runtime.demo:
            return reply(False, "演示模式不会锁定电脑")
        ok = await asyncio.to_thread(runtime.system.lock)
        return reply(ok, "正在锁定电脑" if ok else "锁定失败")
    if action == "monitor_off":
        if runtime.demo:
            return reply(False, "演示模式不会关闭屏幕")
        ok = await asyncio.to_thread(runtime.system.monitor_off)
        return reply(ok, "已关闭显示器，移动鼠标即可唤醒" if ok else "操作失败")
    if action == "activate_window":
        if runtime.demo:
            return reply(True, "演示模式：已切换窗口")
        if runtime.taskbar is None:
            return reply(False, "任务栏不可用")
        ok, message = await asyncio.to_thread(
            runtime.taskbar.activate, payload.get("hwnd")
        )
        return reply(ok, message)
    if action == "open_url":
        if runtime.demo:
            return reply(False, "演示模式不会打开浏览器")
        ok, message = await asyncio.to_thread(runtime.system.open_url, str(payload.get("url") or ""))
        return reply(ok, message)
    if action == "cleanup_memory":
        if runtime.demo:
            result = {
                "ok": True,
                "trimmed": 9,
                "skipped": 23,
                "failed": 0,
                "touched_mb": 1620.0,
                "freed_bytes": 428 * 1024 * 1024,
                "before_percent": 63.0,
                "after_percent": 59.2,
                "available": 13_200_000_000,
                "total": 32 * 1024**3,
                "elapsed_ms": 210,
            }
            return reply(True, "演示模式：已模拟整理 9 个进程", result)
        try:
            result = await asyncio.to_thread(runtime.system.cleanup_memory)
        except Exception as exc:
            log(f"内存整理失败: {exc!r}")
            return reply(False, "内存整理失败")
        if not result.get("ok"):
            return reply(False, result.get("error") or "内存整理失败", result)
        log(
            "内存整理完成 · {trimmed} 个进程 · 可用 {freed}".format(
                trimmed=result.get("trimmed", 0),
                freed=human_bytes(result.get("freed_bytes", 0)),
            )
        )
        return reply(
            True,
            "已整理 {n} 个进程".format(n=result.get("trimmed", 0)),
            result,
        )
    if action == "lyrics_retry":
        key = runtime.lyrics_key
        if not key or key == "demo":
            return reply(False, "当前没有可重试的歌曲")
        if runtime.lyrics_task and not runtime.lyrics_task.done():
            runtime.lyrics_task.cancel()
        if runtime.lyrics:
            runtime.lyrics.forget(key)
        runtime.lyrics_data = None
        runtime.lyrics_status = "loading"
        media = (runtime.last_state or {}).get("media", {})
        track = {
            "title": media.get("title", ""),
            "artist": media.get("artist", ""),
            "album": media.get("album", ""),
            "duration": media.get("duration", 0),
        }
        runtime.lyrics_task = asyncio.create_task(_fetch_lyrics(runtime, key, track))
        return reply(True, "正在重新匹配歌词")
    if action == "request_state":
        if runtime.last_state:
            return reply(True, "", {"state": runtime.last_state})
        return reply(False, "状态还没准备好")
    return reply(False, f"未知操作: {action}")


def create_app(runtime: Runtime) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        log("正在初始化系统采集…")
        await runtime.media.start()
        if runtime.lyrics:
            await runtime.lyrics.start()
        runtime.metrics.start()
        if runtime.spectrum is not None:
            runtime.spectrum.start()
        tasks = [asyncio.create_task(state_loop(runtime), name="pulsedeck-state")]
        tasks.append(asyncio.create_task(spectrum_loop(runtime), name="pulsedeck-spectrum"))
        if runtime.adb:
            tasks.append(asyncio.create_task(adb_loop(runtime), name="pulsedeck-adb"))
        log("服务已就绪，等待手机连接")
        try:
            yield
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            if runtime.lyrics_task:
                runtime.lyrics_task.cancel()
                await asyncio.gather(runtime.lyrics_task, return_exceptions=True)
            if runtime.lyrics:
                await runtime.lyrics.close()
            runtime.metrics.close()
            if runtime.spectrum is not None:
                runtime.spectrum.stop()
            log("已停止")

    app = FastAPI(title=APP_NAME, version=APP_VERSION, lifespan=lifespan, docs_url=None, redoc_url=None)

    @app.middleware("http")
    async def cors_middleware(request: Request, call_next):
        origin = request.headers.get("origin")
        allowed = origin is not None and origin in _allowed_origins(runtime.port)
        if request.method == "OPTIONS":
            response = Response(status_code=204)
        else:
            response = await call_next(request)
        if allowed:
            response.headers["Access-Control-Allow-Origin"] = "*"
            response.headers["Vary"] = "Origin"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type"
            response.headers["Access-Control-Allow-Private-Network"] = "true"
            response.headers["Access-Control-Expose-Headers"] = (
                "X-PulseDeck-Name, X-PulseDeck-Width, X-PulseDeck-Height, X-PulseDeck-Bytes"
            )
        return response

    @app.get("/api/health")
    async def health():
        return {
            "ok": True,
            "app": APP_NAME,
            "version": APP_VERSION,
            "demo": runtime.demo,
            "pid": os.getpid(),
            "started": int(runtime.started_at * 1000),
        }

    @app.get("/api/state")
    async def api_state():
        if runtime.last_state is None:
            return await build_state(runtime)
        return runtime.last_state

    @app.get("/api/lyrics/{key}")
    async def api_lyrics(key: str):
        if runtime.lyrics and runtime.lyrics_key == key and runtime.lyrics_data:
            return runtime.lyrics_data
        if runtime.lyrics:
            data = runtime.lyrics.peek(key)
            if data:
                return data
        return JSONResponse({"status": "pending"}, status_code=404)

    @app.get("/api/art/{key}")
    async def api_art(key: str):
        try:
            found = await runtime.media.artwork(key)
        except Exception:
            found = None
        if not found:
            return Response(status_code=404)
        data, mime = found
        return Response(
            content=data,
            media_type=mime,
            headers={"Cache-Control": "public, max-age=86400"},
        )

    @app.get("/api/icon/pid/{pid}")
    async def api_icon_pid(pid: int):
        if runtime.icons is None or pid <= 0:
            return JSONResponse({"ok": False, "error": "图标不可用"}, status_code=404)
        png = await asyncio.to_thread(runtime.icons.png_for_pid, pid)
        if not png:
            return JSONResponse({"ok": False, "error": "图标不可用"}, status_code=404)
        return FileResponse(
            png,
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    @app.get("/api/icon/launcher/{app_id}")
    async def api_icon_launcher(app_id: str):
        if runtime.icons is None or runtime.launcher is None:
            return JSONResponse({"ok": False, "error": "图标不可用"}, status_code=404)
        source = await asyncio.to_thread(runtime.launcher.icon_source, app_id)
        if not source:
            return JSONResponse({"ok": False, "error": "图标不可用"}, status_code=404)
        png = await asyncio.to_thread(runtime.icons.png_for_path, source)
        if not png:
            return JSONResponse({"ok": False, "error": "图标不可用"}, status_code=404)
        return FileResponse(
            png,
            media_type="image/png",
            headers={"Cache-Control": "public, max-age=86400"},
        )

    @app.get("/api/screenshot")
    async def api_screenshot():
        if runtime.screenshot is None:
            return JSONResponse({"ok": False, "error": "截屏服务不可用"}, status_code=503)
        try:
            info = await asyncio.to_thread(runtime.screenshot.capture)
        except Exception as exc:
            log(f"截屏失败: {exc!r}")
            return JSONResponse(
                {"ok": False, "error": "截屏失败，请确认电脑已解锁并点亮屏幕"},
                status_code=500,
            )
        log(f"截屏完成 · {info['width']}x{info['height']} · {human_bytes(info['bytes'])}")
        return FileResponse(
            info["path"],
            media_type="image/png",
            headers={
                "Cache-Control": "no-store",
                "X-PulseDeck-Name": info["name"],
                "X-PulseDeck-Width": str(info["width"]),
                "X-PulseDeck-Height": str(info["height"]),
                "X-PulseDeck-Bytes": str(info["bytes"]),
            },
        )

    @app.get("/api/screenshot/file/{name}")
    async def api_screenshot_file(name: str):
        if runtime.screenshot is None:
            return JSONResponse({"ok": False, "error": "截屏服务不可用"}, status_code=404)
        path = runtime.screenshot.file(name)
        if not path:
            return JSONResponse({"ok": False, "error": "截图不存在"}, status_code=404)
        return FileResponse(
            path,
            media_type="image/png",
            filename=name,
            headers={"Cache-Control": "no-store"},
        )

    @app.get("/api/launcher")
    async def api_launcher():
        assert runtime.launcher is not None
        data = await asyncio.to_thread(runtime.launcher.snapshot)
        return {"ok": True, **data}

    @app.post("/api/launcher/refresh")
    async def api_launcher_refresh():
        assert runtime.launcher is not None
        await asyncio.to_thread(runtime.launcher.refresh)
        data = await asyncio.to_thread(runtime.launcher.snapshot)
        return {"ok": True, **data}

    @app.post("/api/launcher/toggle")
    async def api_launcher_toggle(request: Request):
        assert runtime.launcher is not None
        try:
            body = await request.json()
        except Exception:
            return JSONResponse({"ok": False, "error": "请求格式错误"}, status_code=400)
        app_id = str((body or {}).get("id") or "")
        if not app_id:
            return JSONResponse({"ok": False, "error": "应用 ID 为空"}, status_code=400)
        ok, message, selected = await asyncio.to_thread(runtime.launcher.toggle, app_id)
        if not ok:
            return JSONResponse({"ok": False, "error": message, "selected": selected}, status_code=404)
        data = await asyncio.to_thread(runtime.launcher.snapshot)
        return {"ok": True, "message": message, "selected": selected, **data}

    @app.post("/api/launcher/launch")
    async def api_launcher_launch(request: Request):
        assert runtime.launcher is not None
        try:
            body = await request.json()
        except Exception:
            return JSONResponse({"ok": False, "error": "请求格式错误"}, status_code=400)
        app_id = str((body or {}).get("id") or "")
        if not app_id:
            return JSONResponse({"ok": False, "error": "应用 ID 为空"}, status_code=400)
        ok, message = await asyncio.to_thread(runtime.launcher.launch, app_id)
        return {"ok": ok, "message": message}

    @app.get("/api/transfer")
    async def api_transfer_list():
        assert runtime.transfer is not None
        return {"ok": True, "messages": await asyncio.to_thread(runtime.transfer.messages)}

    @app.post("/api/transfer/text")
    async def api_transfer_text(request: Request):
        assert runtime.transfer is not None
        try:
            body = await request.json()
        except Exception:
            return JSONResponse({"ok": False, "error": "请求格式错误"}, status_code=400)
        text = str((body or {}).get("text") or "").strip()
        sender = str((body or {}).get("sender") or "pc")
        sender_name = str((body or {}).get("sender_name") or "")[:40]
        sender_id = str((body or {}).get("sender_id") or "")[:64]
        if not text:
            return JSONResponse({"ok": False, "error": "消息为空"}, status_code=400)
        if len(text) > 4000:
            return JSONResponse({"ok": False, "error": "消息过长"}, status_code=400)
        if sender not in {"pc", "phone"}:
            return JSONResponse({"ok": False, "error": "未知发送端"}, status_code=400)
        try:
            message = await asyncio.to_thread(
                runtime.transfer.add_text, sender, text, sender_name, sender_id
            )
        except Exception as exc:
            log(f"写入传输消息失败: {exc!r}")
            return JSONResponse({"ok": False, "error": "保存失败"}, status_code=500)
        await push_transfer_message(runtime, message)
        return {"ok": True, "message": message}

    @app.post("/api/transfer/file")
    async def api_transfer_file(
        file: UploadFile = File(...),
        sender: str = Form("pc"),
        sender_name: str = Form(""),
        sender_id: str = Form(""),
    ):
        assert runtime.transfer is not None
        if sender not in {"pc", "phone"}:
            return JSONResponse({"ok": False, "error": "未知发送端"}, status_code=400)
        sender_name = str(sender_name or "")[:40]
        sender_id = str(sender_id or "")[:64]
        name = safe_filename(file.filename, "file.bin")
        TRANSFER_TMP.mkdir(parents=True, exist_ok=True)
        temp = TRANSFER_TMP / (uuid.uuid4().hex + ".part")
        size = 0
        try:
            with temp.open("wb") as handle:
                while True:
                    chunk = await file.read(1024 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > MAX_UPLOAD:
                        handle.close()
                        temp.unlink(missing_ok=True)
                        return JSONResponse(
                            {"ok": False, "error": f"文件超过 {human_bytes(MAX_UPLOAD)} 上限"},
                            status_code=413,
                        )
                    handle.write(chunk)
            mime = file.content_type or mimetypes.guess_type(name)[0] or "application/octet-stream"
            message = await asyncio.to_thread(
                runtime.transfer.add_file,
                sender,
                name,
                temp,
                size,
                mime,
                sender_name,
                sender_id,
            )
        except Exception as exc:
            temp.unlink(missing_ok=True)
            log(f"传输文件写入失败: {exc!r}")
            return JSONResponse({"ok": False, "error": "保存失败"}, status_code=500)
        finally:
            await file.close()
        await push_transfer_message(runtime, message)
        log(f"传输助手收到文件: {name} · {human_bytes(size)} · {sender}")
        return {"ok": True, "message": message}

    @app.get("/api/transfer/file/{message_id}")
    async def api_transfer_file_get(message_id: str):
        assert runtime.transfer is not None
        found = runtime.transfer.file(message_id)
        if not found:
            return JSONResponse({"ok": False, "error": "文件不存在"}, status_code=404)
        path, info = found
        return FileResponse(
            path,
            filename=info.get("name") or path.name,
            media_type=info.get("mime") or "application/octet-stream",
            headers={"Cache-Control": "no-store"},
        )

    @app.get("/transfer")
    async def transfer_page():
        page = WEB_DIR / "transfer.html"
        if not page.is_file():
            return JSONResponse({"ok": False, "error": "传输助手页面不存在"}, status_code=404)
        return FileResponse(page, media_type="text/html", headers={"Cache-Control": "no-store"})

    @app.get("/api/share")
    async def api_share():
        files = []
        root = SHARE_DIR.resolve()
        try:
            entries = sorted(
                SHARE_DIR.iterdir(),
                key=lambda item: item.stat().st_mtime if item.is_file() else 0,
                reverse=True,
            )
        except FileNotFoundError:
            entries = []
        for entry in entries:
            try:
                path = entry.resolve()
                if not path.is_file() or path.parent != root or entry.name.startswith("."):
                    continue
                stat = path.stat()
                files.append({
                    "name": entry.name,
                    "size": stat.st_size,
                    "mtime": int(stat.st_mtime * 1000),
                    "mime": mimetypes.guess_type(entry.name)[0] or "application/octet-stream",
                })
                if len(files) >= 200:
                    break
            except OSError:
                continue
        return {"ok": True, "files": files, "dir": str(SHARE_DIR)}

    @app.get("/api/share/{name}")
    async def api_share_file(name: str):
        root = SHARE_DIR.resolve()
        if not name or name != Path(name).name or name in {".", ".."}:
            return JSONResponse({"ok": False, "error": "文件名无效"}, status_code=404)
        try:
            path = (SHARE_DIR / name).resolve()
        except OSError:
            return JSONResponse({"ok": False, "error": "文件不存在"}, status_code=404)
        if path.parent != root or not path.is_file() or name.startswith("."):
            return JSONResponse({"ok": False, "error": "文件不存在"}, status_code=404)
        return FileResponse(
            path,
            filename=name,
            media_type=mimetypes.guess_type(name)[0] or "application/octet-stream",
            headers={"Cache-Control": "no-store"},
        )

    @app.post("/api/upload")
    async def api_upload(request: Request, file: UploadFile = File(...)):
        name = safe_filename(file.filename, "upload.bin")
        day = datetime.now().strftime("%Y-%m-%d")
        target_dir = UPLOAD_DIR / day
        target_dir.mkdir(parents=True, exist_ok=True)
        target = unique_path(target_dir, name)
        size = 0
        try:
            with target.open("wb") as handle:
                while True:
                    chunk = await file.read(1024 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > MAX_UPLOAD:
                        handle.close()
                        target.unlink(missing_ok=True)
                        return JSONResponse(
                            {"ok": False, "error": f"文件超过 {human_bytes(MAX_UPLOAD)} 上限"},
                            status_code=413,
                        )
                    handle.write(chunk)
        except Exception as exc:
            target.unlink(missing_ok=True)
            log(f"接收文件失败: {exc!r}")
            return JSONResponse({"ok": False, "error": "写入文件失败"}, status_code=500)
        finally:
            await file.close()
        log(f"手机传来文件: {target.name} · {human_bytes(size)}")
        return {
            "ok": True,
            "name": target.name,
            "size": size,
            "path": str(target),
            "dir": str(target_dir),
        }

    @app.websocket("/ws")
    async def websocket_endpoint(ws: WebSocket):
        origin = ws.headers.get("origin")
        if not _origin_ok(origin, runtime.port):
            await ws.close(code=1008)
            return
        host = ws.client.host if ws.client else ""
        if host not in {"127.0.0.1", "::1", "localhost", ""}:
            await ws.close(code=1008)
            return
        await ws.accept()
        raw_name = (ws.query_params.get("name") or "").replace("\r", " ").replace("\n", " ").strip()
        raw_id = (ws.query_params.get("id") or "").strip()
        client = Client(
            websocket=ws,
            label=raw_name[:40] or _client_label(ws),
            id=raw_id[:64] or uuid.uuid4().hex,
        )
        runtime.clients.add(client)
        runtime.phone_seen_at = time.time()
        log(f"{client.label} 已连接 · 在线 {len(runtime.clients)}")
        try:
            if runtime.last_state:
                await send_payload(client, {"type": "state", "state": runtime.last_state})
            else:
                state = await build_state(runtime)
                runtime.last_state = state
                await send_payload(client, {"type": "state", "state": state})
            lyrics = runtime.lyrics_payload()
            if lyrics:
                await send_payload(client, lyrics)
            if runtime.last_spectrum:
                await send_payload(
                    client,
                    {"type": "spectrum", "bins": runtime.last_spectrum, "ts": now_ms()},
                )
            while True:
                text = await ws.receive_text()
                if len(text) > 600_000:
                    continue
                try:
                    payload = json.loads(text)
                except ValueError:
                    continue
                if not isinstance(payload, dict):
                    continue
                action = str(payload.get("type") or "")
                if action == "ping":
                    await send_payload(client, {"type": "pong", "now": now_ms()})
                    continue
                result = await handle_command(runtime, action, payload)
                await send_payload(client, result)
        except WebSocketDisconnect:
            pass
        except Exception as exc:
            log(f"WebSocket 异常: {exc!r}")
        finally:
            runtime.clients.discard(client)
            log(f"{client.label} 已断开 · 在线 {len(runtime.clients)}")

    if WEB_DIR.exists():
        app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
    else:
        log(f"警告：找不到界面目录 {WEB_DIR}")

    return app


def _port_health(port: int) -> dict | None:
    try:
        with urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1.2) as response:
            if response.status != 200:
                return None
            data = json.loads(response.read().decode("utf-8"))
            if data.get("app") == APP_NAME:
                return data
    except Exception:
        return None
    return None


def _brief_adb_connect(root: Path, port: int, open_app: bool) -> None:
    try:
        bridge = AdbBridge(root, port, log=log, open_app=open_app)
        bridge._ensure_server()
        bridge._tick_sync()
        state = bridge.state()
        if state.get("connected"):
            log("USB 数据通道已就绪，App 已尝试打开")
        else:
            log("没有检测到可用的 USB 设备，已存在的服务仍在运行")
    except Exception as exc:
        log(f"尝试唤醒手机失败: {exc!r}")


def print_banner(runtime: Runtime, args: argparse.Namespace) -> None:
    mode = "演示模式" if runtime.demo else "实时模式"
    print("")
    print("  ┌──────────────────────────────────────────────┐")
    print("  │   PULSEDECK · 电脑伴侣                       │")
    print("  │   电脑参数 / 同步歌词 / 遥控                 │")
    print("  └──────────────────────────────────────────────┘")
    print(f"  {mode}   本机预览: http://127.0.0.1:{runtime.port}")
    print(f"  USB 通道: adb reverse tcp:{runtime.port} tcp:{runtime.port}")
    print("")
    if runtime.demo:
        print("  演示数据已启用：不会读取真实媒体，也不会执行锁屏等操作。")
    else:
        print("  手机端：PulseDeck App；数据线连接并开启 USB 调试后会自动握手。")
        print("  如果手机还没装 App，请先运行 install.bat。")
    print("  按 Ctrl+C 停止。")
    print("")


async def amain(args: argparse.Namespace) -> None:
    ensure_dpi_aware()
    port = int(args.port)
    existing = _port_health(port)
    if existing:
        log(f"PulseDeck 已经在运行（PID {existing.get('pid')}），不重复启动。")
        _brief_adb_connect(ROOT, port, not args.no_open)
        return
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ART_DIR.mkdir(parents=True, exist_ok=True)
    LYRICS_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    SHARE_DIR.mkdir(parents=True, exist_ok=True)
    TRANSFER_DIR.mkdir(parents=True, exist_ok=True)
    TRANSFER_TMP.mkdir(parents=True, exist_ok=True)
    SCREENS_DIR.mkdir(parents=True, exist_ok=True)

    if args.demo:
        metrics: Any = DemoMetrics()
        media: Any = DemoMedia(ART_DIR)
        lyrics_service = None
        spectrum = None
    else:
        metrics = MetricsCollector()
        media = MediaController(ART_DIR, log=log)
        lyrics_service = LyricsService(LYRICS_DIR, log=log)
        spectrum = SpectrumAnalyzer(log=log)
    transfer_store = TransferStore(TRANSFER_DIR)
    taskbar = DemoTaskbar() if args.demo else Taskbar(log=log)
    launcher = DemoLauncher() if args.demo else LauncherManager(DATA_DIR / "launcher", log=log)
    icons = IconCache(DATA_DIR / "icons")
    screenshot = ScreenshotService(SCREENS_DIR, log=log, demo=bool(args.demo))
    adb = None
    if not args.no_adb:
        adb = AdbBridge(ROOT, port, log=log, open_app=not args.no_open)

    runtime = Runtime(
        port=port,
        demo=bool(args.demo),
        metrics=metrics,
        media=media,
        lyrics=lyrics_service,
        spectrum=spectrum,
        transfer=transfer_store,
        taskbar=taskbar,
        launcher=launcher,
        icons=icons,
        screenshot=screenshot,
        volume=VolumeController(),
        system=WindowsSystem(),
        adb=adb,
    )
    app = create_app(runtime)
    print_banner(runtime, args)
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="warning",
        access_log=False,
        ws_ping_interval=20,
        ws_ping_timeout=20,
    )
    server = uvicorn.Server(config)
    if args.preview:
        async def open_preview() -> None:
            await asyncio.sleep(1.2)
            webbrowser.open(f"http://127.0.0.1:{port}/")
        asyncio.create_task(open_preview())
    await server.serve()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="PulseDeck PC agent")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--demo", action="store_true", help="使用演示数据，不读取真实媒体")
    parser.add_argument("--no-adb", action="store_true", help="不检测 USB 设备")
    parser.add_argument("--no-open", action="store_true", help="不自动打开手机 App")
    parser.add_argument("--preview", action="store_true", help="启动后在电脑浏览器打开预览")
    return parser.parse_args()


if __name__ == "__main__":
    cli_args = parse_args()
    try:
        asyncio.run(amain(cli_args))
    except KeyboardInterrupt:
        pass
    except OSError as exc:
        log(f"启动失败：{exc}")
        input("按回车退出…")
    except Exception as exc:
        log(f"未处理的异常：{exc!r}")
        input("按回车退出…")

