"""Visible Windows taskbar windows for the PulseDeck overview dock."""
from __future__ import annotations

import ctypes
import os
import time
from ctypes import wintypes
from typing import Any, Callable

try:
    import psutil
except Exception:  # pragma: no cover
    psutil = None

LogFn = Callable[[str], None]

GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
DWMWA_CLOAKED = 14
SW_SHOW = 5
SW_RESTORE = 9

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
dwmapi = ctypes.windll.dwmapi

EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows.argtypes = [EnumWindowsProc, wintypes.LPARAM]
user32.EnumWindows.restype = wintypes.BOOL
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindow.argtypes = [wintypes.HWND]
user32.IsIconic.argtypes = [wintypes.HWND]
user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.BringWindowToTop.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
kernel32.GetCurrentThreadId.restype = wintypes.DWORD


class _Rect(ctypes.Structure):
    _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG), ("right", wintypes.LONG), ("bottom", wintypes.LONG)]


user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(_Rect)]


class Taskbar:
    MAX_WINDOWS = 8

    def __init__(self, log: LogFn | None = None) -> None:
        self.log = log or (lambda _msg: None)
        self._last_error = ""
        self._name_cache: dict[int, tuple[float, str]] = {}

    def _process_name(self, pid: int) -> str:
        if psutil is None:
            return "应用"
        now = time.monotonic()
        cached = self._name_cache.get(pid)
        if cached and now - cached[0] < 8:
            return cached[1]
        try:
            name = psutil.Process(pid).name() or "应用"
        except Exception:
            name = "应用"
        self._name_cache[pid] = (now, name)
        return name

    def snapshot(self) -> list[dict[str, Any]]:
        windows: list[dict[str, Any]] = []
        own_pid = os.getpid()
        try:
            foreground = int(user32.GetForegroundWindow() or 0)
        except Exception:
            foreground = 0

        def collect(hwnd, _lparam):  # noqa: ANN001
            try:
                handle = int(hwnd)
                if not user32.IsWindowVisible(hwnd):
                    return True
                title_len = user32.GetWindowTextLengthW(hwnd)
                if title_len <= 0:
                    return True
                title_buf = ctypes.create_unicode_buffer(title_len + 1)
                user32.GetWindowTextW(hwnd, title_buf, title_len + 1)
                title = "".join(ch for ch in (title_buf.value or "") if ch.isprintable() and ch != "\u200b").strip()
                if not title or title in {"Program Manager", "Windows Input Experience"}:
                    return True
                ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                if ex_style & WS_EX_TOOLWINDOW:
                    return True
                try:
                    cloaked = ctypes.c_int(0)
                    dwmapi.DwmGetWindowAttribute(
                        hwnd, DWMWA_CLOAKED, ctypes.byref(cloaked), ctypes.sizeof(cloaked)
                    )
                    if cloaked.value:
                        return True
                except Exception:
                    pass
                rect = _Rect()
                if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                    return True
                if rect.right - rect.left < 80 or rect.bottom - rect.top < 40:
                    return True
                pid = wintypes.DWORD(0)
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if not pid.value or int(pid.value) == own_pid:
                    return True
                process = self._process_name(int(pid.value))
                if process.lower() in {"textinputhost.exe", "searchhost.exe"}:
                    return True
                windows.append({
                    "hwnd": str(handle),
                    "title": title[:100],
                    "process": process[:80],
                    "pid": int(pid.value),
                    "active": handle == foreground,
                    "minimized": bool(user32.IsIconic(hwnd)),
                    "icon": f"/api/icon/pid/{int(pid.value)}",
                })
            except Exception:
                return True
            return True

        try:
            user32.EnumWindows(EnumWindowsProc(collect), 0)
        except Exception as exc:
            text = f"{type(exc).__name__}: {exc}"
            if text != self._last_error:
                self._last_error = text
                self.log(f"读取任务栏窗口失败: {text}")
            return []
        windows.sort(key=lambda item: (item["process"].lower(), item["title"].lower()))
        return windows[: self.MAX_WINDOWS]

    def activate(self, hwnd_value: Any) -> tuple[bool, str]:
        try:
            hwnd = int(hwnd_value)
        except Exception:
            return False, "窗口句柄无效"
        if not hwnd or not user32.IsWindow(hwnd) or not user32.IsWindowVisible(hwnd):
            return False, "窗口已经关闭"
        try:
            user32.ShowWindow(hwnd, SW_RESTORE if user32.IsIconic(hwnd) else SW_SHOW)
            user32.BringWindowToTop(hwnd)
            if user32.SetForegroundWindow(hwnd):
                return True, "已切换到该窗口"
            foreground = int(user32.GetForegroundWindow() or 0)
            fg_pid = wintypes.DWORD(0)
            target_pid = wintypes.DWORD(0)
            fg_thread = user32.GetWindowThreadProcessId(foreground, ctypes.byref(fg_pid)) if foreground else 0
            target_thread = user32.GetWindowThreadProcessId(hwnd, ctypes.byref(target_pid))
            current_thread = kernel32.GetCurrentThreadId()
            if fg_thread and target_thread:
                user32.AttachThreadInput(current_thread, fg_thread, True)
                user32.BringWindowToTop(hwnd)
                user32.SetForegroundWindow(hwnd)
                user32.AttachThreadInput(current_thread, fg_thread, False)
            ok = int(user32.GetForegroundWindow() or 0) == hwnd
            return ok, "已切换到该窗口" if ok else "系统未允许切换窗口"
        except Exception as exc:
            self.log(f"切换窗口失败: {exc!r}")
            return False, "切换窗口失败"


class DemoTaskbar:
    def snapshot(self) -> list[dict[str, Any]]:
        return [
            {"hwnd": "1001", "title": "PulseDeck · README.md - Visual Studio Code", "process": "Code.exe", "pid": 4212, "active": True, "minimized": False},
            {"hwnd": "1002", "title": "文件传输助手 · PulseDeck - Microsoft Edge", "process": "msedge.exe", "pid": 5124, "active": False, "minimized": False},
            {"hwnd": "1003", "title": "下载", "process": "explorer.exe", "pid": 3260, "active": False, "minimized": False},
            {"hwnd": "1004", "title": "Spotify Premium", "process": "Spotify.exe", "pid": 7812, "active": False, "minimized": False},
            {"hwnd": "1005", "title": "微信", "process": "WeChat.exe", "pid": 6340, "active": False, "minimized": True},
        ]

    def activate(self, _hwnd: Any) -> tuple[bool, str]:
        return True, "演示模式：已切换窗口"
