"""Windows system controls: volume, clipboard, lock and monitor power."""
from __future__ import annotations

import ctypes
import os
import time
import webbrowser
from ctypes import wintypes
from typing import Any
from urllib.parse import urlparse

from .util import clamp

CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002


class VolumeController:
    def __init__(self) -> None:
        self._iface = None
        self._last_try = 0.0
        self._available: bool | None = None
        self._last_error = ""

    def _init(self) -> bool:
        if self._iface is not None:
            return True
        if time.monotonic() - self._last_try < 5:
            return False
        self._last_try = time.monotonic()
        try:
            from pycaw.pycaw import AudioUtilities

            device = AudioUtilities.GetSpeakers()
            self._iface = device.EndpointVolume
            self._available = True
            self._last_error = ""
            return True
        except Exception as exc:
            self._iface = None
            self._available = False
            self._last_error = repr(exc)
            return False

    def snapshot(self) -> dict[str, Any]:
        if not self._init():
            return {"level": 0, "muted": False, "available": False, "error": self._last_error}
        try:
            level = float(self._iface.GetMasterVolumeLevelScalar())
            muted = bool(self._iface.GetMute())
            return {
                "level": int(round(clamp(level, 0.0, 1.0) * 100)),
                "muted": muted,
                "available": True,
                "error": "",
            }
        except Exception as exc:
            self._iface = None
            self._available = False
            self._last_error = repr(exc)
            return {"level": 0, "muted": False, "available": False, "error": self._last_error}

    def set_level(self, level: float) -> dict[str, Any]:
        if not self._init():
            return {"ok": False, "error": "系统音量控制不可用"}
        try:
            scalar = clamp(float(level) / 100.0, 0.0, 1.0)
            self._iface.SetMasterVolumeLevelScalar(scalar, None)
            if scalar > 0:
                self._iface.SetMute(False, None)
            return {"ok": True, "level": int(round(scalar * 100))}
        except Exception as exc:
            self._iface = None
            return {"ok": False, "error": str(exc)}

    def set_mute(self, muted: bool) -> dict[str, Any]:
        if not self._init():
            return {"ok": False, "error": "系统音量控制不可用"}
        try:
            self._iface.SetMute(bool(muted), None)
            return {"ok": True, "muted": bool(muted)}
        except Exception as exc:
            self._iface = None
            return {"ok": False, "error": str(exc)}


class WindowsSystem:
    def __init__(self) -> None:
        self._user32 = ctypes.windll.user32 if hasattr(ctypes, "windll") else None
        self._kernel32 = ctypes.windll.kernel32 if hasattr(ctypes, "windll") else None
        if self._user32:
            self._user32.OpenClipboard.argtypes = [wintypes.HWND]
            self._user32.OpenClipboard.restype = wintypes.BOOL
            self._user32.GetClipboardData.argtypes = [wintypes.UINT]
            self._user32.GetClipboardData.restype = wintypes.HANDLE
            self._user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
            self._user32.SetClipboardData.restype = wintypes.HANDLE
            self._user32.CloseClipboard.argtypes = []
            self._user32.CloseClipboard.restype = wintypes.BOOL
            self._user32.SendMessageW.argtypes = [
                wintypes.HWND,
                wintypes.UINT,
                wintypes.WPARAM,
                wintypes.LPARAM,
            ]
            self._user32.SendMessageW.restype = wintypes.LPARAM
            self._kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
            self._kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
            self._kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            self._kernel32.GlobalLock.restype = ctypes.c_void_p
            self._kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            self._kernel32.GlobalUnlock.restype = wintypes.BOOL
            self._kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
            self._kernel32.GlobalFree.restype = wintypes.HGLOBAL
            self._kernel32.GlobalSize.argtypes = [wintypes.HGLOBAL]
            self._kernel32.GlobalSize.restype = ctypes.c_size_t
            self._kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
            self._kernel32.OpenProcess.restype = wintypes.HANDLE
            self._kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
            self._kernel32.CloseHandle.restype = wintypes.BOOL
            self._psapi = ctypes.windll.psapi
            self._psapi.EmptyWorkingSet.argtypes = [wintypes.HANDLE]
            self._psapi.EmptyWorkingSet.restype = wintypes.BOOL
        else:
            self._psapi = None

    def _open_clipboard(self) -> bool:
        if not self._user32:
            return False
        for _ in range(6):
            if self._user32.OpenClipboard(None):
                return True
            time.sleep(0.02)
        return False

    def get_clipboard(self) -> str:
        if not self._user32 or not self._open_clipboard():
            return ""
        try:
            handle = self._user32.GetClipboardData(CF_UNICODETEXT)
            if not handle:
                return ""
            pointer = self._kernel32.GlobalLock(handle)
            if not pointer:
                return ""
            try:
                return ctypes.wstring_at(pointer)
            finally:
                self._kernel32.GlobalUnlock(handle)
        except Exception:
            return ""
        finally:
            self._user32.CloseClipboard()

    def set_clipboard(self, text: str) -> bool:
        if not self._user32 or not self._open_clipboard():
            return False
        try:
            self._user32.EmptyClipboard()
            data = (text + "\0").encode("utf-16-le")
            handle = self._kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
            if not handle:
                return False
            pointer = self._kernel32.GlobalLock(handle)
            if not pointer:
                self._kernel32.GlobalFree(handle)
                return False
            try:
                ctypes.memmove(pointer, data, len(data))
            finally:
                self._kernel32.GlobalUnlock(handle)
            if not self._user32.SetClipboardData(CF_UNICODETEXT, handle):
                self._kernel32.GlobalFree(handle)
                return False
            return True
        except Exception:
            return False
        finally:
            self._user32.CloseClipboard()

    def lock(self) -> bool:
        if not self._user32:
            return False
        try:
            return bool(self._user32.LockWorkStation())
        except Exception:
            return False

    def monitor_off(self) -> bool:
        if not self._user32:
            return False
        try:
            self._user32.SendMessageW(0xFFFF, 0x0112, 0xF170, 2)
            return True
        except Exception:
            return False

    def cleanup_memory(self) -> dict:
        """Trim working sets of safely accessible non-critical processes.

        This never terminates a process. It asks Windows to page out resident
        pages of idle, memory-heavy background processes; the OS can page them
        back in if the app needs them again.
        """
        try:
            import psutil
        except Exception as exc:
            return {"ok": False, "error": f"psutil 不可用: {exc}"}

        protected = {
            "system", "system idle process", "registry", "memory compression",
            "secure system", "smss.exe", "csrss.exe", "wininit.exe", "services.exe",
            "lsass.exe", "winlogon.exe", "svchost.exe", "fontdrvhost.exe",
            "dwm.exe", "audiodg.exe", "explorer.exe", "sihost.exe", "ctfmon.exe",
            "msmpeng.exe", "securityhealthservice.exe", "nissrv.exe",
            "pulsedeck", "python.exe", "deepseek harness.exe",
        }
        own_pid = os.getpid()
        started = time.perf_counter()
        before = psutil.virtual_memory()
        trimmed = 0
        skipped = 0
        failed = 0
        touched_mb = 0.0
        try:
            iterator = psutil.process_iter(["pid", "name", "memory_info"])
        except Exception as exc:
            return {"ok": False, "error": str(exc), "trimmed": 0}
        for proc in iterator:
            try:
                info = proc.info
                pid = int(info.get("pid") or 0)
                name = str(info.get("name") or "").lower()
                mem = info.get("memory_info")
                if not pid or pid == own_pid or not mem:
                    continue
                if name in protected or "pulsedeck" in name:
                    skipped += 1
                    continue
                rss = int(mem.rss or 0)
                if rss < 128 * 1024 * 1024:
                    skipped += 1
                    continue
                handle = self._kernel32.OpenProcess(0x0400 | 0x0100, False, pid)
                if not handle:
                    failed += 1
                    continue
                try:
                    if self._psapi.EmptyWorkingSet(handle):
                        trimmed += 1
                        touched_mb += rss / 1024 / 1024
                    else:
                        failed += 1
                finally:
                    self._kernel32.CloseHandle(handle)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess, ValueError, OSError):
                failed += 1
                continue
        after = psutil.virtual_memory()
        freed = max(0, int(after.available - before.available))
        return {
            "ok": True,
            "trimmed": trimmed,
            "skipped": skipped,
            "failed": failed,
            "touched_mb": round(touched_mb, 1),
            "freed_bytes": freed,
            "before_percent": round(before.percent, 1),
            "after_percent": round(after.percent, 1),
            "available": after.available,
            "total": after.total,
            "elapsed_ms": int((time.perf_counter() - started) * 1000),
        }

    @staticmethod
    def open_url(url: str) -> tuple[bool, str]:
        try:
            parsed = urlparse(url.strip())
        except Exception:
            return False, "链接格式不正确"
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return False, "只支持 http / https 链接"
        if len(url) > 4096:
            return False, "链接过长"
        try:
            webbrowser.open(url.strip(), new=2)
            return True, "已在电脑浏览器打开"
        except Exception as exc:
            return False, str(exc)
