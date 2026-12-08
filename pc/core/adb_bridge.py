"""ADB bridge: detect the USB device, keep `adb reverse` alive, launch the app."""
from __future__ import annotations

import asyncio
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Callable

LogFn = Callable[[str], None]
PACKAGE = "com.deepseek.pulsedeck"
ACTIVITY = f"{PACKAGE}/.MainActivity"

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def parse_devices(output: str) -> list[dict[str, str]]:
    devices: list[dict[str, str]] = []
    for raw in (output or "").replace("\r", "").split("\n"):
        line = raw.strip()
        if not line or line.startswith("List of devices") or line.startswith("*"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        serial, state = parts[0], parts[1]
        if not re.match(r"^[A-Za-z0-9._:\-]+$", serial):
            continue
        meta: dict[str, str] = {}
        for token in parts[2:]:
            if ":" in token:
                key, value = token.split(":", 1)
                meta[key] = value
        devices.append(
            {
                "serial": serial,
                "state": state,
                "model": (meta.get("model") or meta.get("device") or "").replace("_", " "),
                "product": meta.get("product") or "",
            }
        )
    return devices


class AdbBridge:
    def __init__(
        self,
        project_root: Path,
        port: int,
        log: LogFn | None = None,
        open_app: bool = True,
    ) -> None:
        self.project_root = project_root
        self.port = port
        self.log = log or (lambda _msg: None)
        self.open_app = open_app
        self.adb = self._find_adb()
        self._adb_tmp = self.project_root / "data" / "adb-tmp"
        try:
            self._adb_tmp.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass
        self._adb_env = os.environ.copy()
        self._adb_env["TEMP"] = str(self._adb_tmp)
        self._adb_env["TMP"] = str(self._adb_tmp)
        self._server_started = False
        self._server_attempt_at = 0.0
        self._last_key = ""
        self._serial = ""
        self._opened: set[str] = set()
        self._app_installed: dict[str, bool] = {}
        self._reverse_at: dict[str, float] = {}
        self._state: dict[str, Any] = {
            "available": bool(self.adb),
            "connected": False,
            "authorized": False,
            "status": "missing" if not self.adb else "searching",
            "serial": "",
            "model": "",
            "reverse": False,
            "app_installed": False,
            "multiple": False,
            "devices": [],
            "last_error": "" if self.adb else "未找到 adb.exe",
        }

    def _find_adb(self) -> str | None:
        candidates = [
            self.project_root / "pc" / "adb" / "adb.exe",
            Path(r"C:\AndroidDev\sdk\platform-tools\adb.exe"),
            Path(os.environ.get("LOCALAPPDATA", "")) / "Android" / "Sdk" / "platform-tools" / "adb.exe",
        ]
        for candidate in candidates:
            if candidate and candidate.is_file():
                return str(candidate)
        found = shutil.which("adb")
        return found

    def _run(self, args: list[str], timeout: float = 8.0) -> tuple[int, str, str]:
        if not self.adb:
            return 1, "", "未找到 adb"
        cmd = [self.adb] + args
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                timeout=timeout,
                creationflags=CREATE_NO_WINDOW,
                encoding="utf-8",
                errors="replace",
                env=self._adb_env,
            )
            return proc.returncode, proc.stdout or "", proc.stderr or ""
        except subprocess.TimeoutExpired:
            return 1, "", "adb 命令超时"
        except Exception as exc:
            return 1, "", str(exc)

    def _ensure_server(self) -> None:
        if self._server_started or not self.adb:
            return
        now = time.monotonic()
        if now - self._server_attempt_at < 2.0:
            return
        self._server_attempt_at = now
        code, out, err = self._run(["start-server"], timeout=10)
        if code != 0:
            # A stale server or an unwritable temp log can wedge the daemon;
            # restart it once with our private TEMP before giving up.
            self._run(["kill-server"], timeout=5)
            code, out, err = self._run(["start-server"], timeout=10)
        self._server_started = code == 0
        if code != 0:
            self.log(f"adb server 启动失败: {(err or out).strip()[:200]}")

    def state(self) -> dict[str, Any]:
        return dict(self._state)

    def _set_state(self, **changes: Any) -> None:
        self._state.update(changes)

    def _log_change(self) -> None:
        s = self._state
        devices = s.get("devices") or []
        key = "|".join(
            [
                str(s.get(k))
                for k in ("connected", "authorized", "serial", "reverse", "app_installed", "status")
            ]
            + [f"{d.get('serial')}:{d.get('reverse')}" for d in devices]
        )
        if key == self._last_key:
            return
        self._last_key = key
        if s["connected"] and s["reverse"]:
            count = len(devices) or 1
            self.log(f"USB 数据通道已建立 · {count} 台设备")
        elif s["authorized"] and not s["reverse"]:
            self.log("检测到手机，但 adb reverse 尚未建立，正在重试…")
        elif s["status"] == "unauthorized":
            self.log("手机未授权 USB 调试：请在手机屏幕上点“允许”，并勾选“始终允许”")
        elif s["status"] == "offline":
            self.log("手机处于 offline 状态，请重新插拔数据线")
        elif s["status"] == "no_device":
            self.log("未检测到已授权的 USB 设备（这个提示只显示一次）")

    async def tick(self) -> None:
        if not self.adb:
            self._state["status"] = "missing"
            return
        await asyncio.to_thread(self._tick_sync)

    def _tick_sync(self) -> None:
        self._ensure_server()
        code, out, err = self._run(["devices", "-l"], timeout=8)
        if code != 0:
            self._server_started = False
            self._set_state(connected=False, authorized=False, status="error", last_error=(err or out).strip()[:200])
            self._log_change()
            return
        devices = parse_devices(out)
        authorized = [d for d in devices if d["state"] == "device"]
        unauthorized = [d for d in devices if d["state"] == "unauthorized"]
        self._set_state(
            available=True,
            multiple=len(authorized) > 1,
            last_error=(err or "").strip()[:200] if code != 0 else "",
        )
        if not authorized:
            if unauthorized:
                self._set_state(
                    connected=False,
                    authorized=False,
                    status="unauthorized",
                    serial=unauthorized[0]["serial"],
                    model=unauthorized[0]["model"],
                    reverse=False,
                    app_installed=False,
                    devices=[],
                )
            else:
                self._set_state(
                    connected=False,
                    authorized=False,
                    status="no_device",
                    serial="",
                    model="",
                    reverse=False,
                    app_installed=False,
                    devices=[],
                )
            self._serial = ""
            self._reverse_at.clear()
            self._opened.clear()
            self._log_change()
            return

        present = {device["serial"] for device in authorized}
        for serial in list(self._opened):
            if serial not in present:
                self._opened.discard(serial)
        for serial in list(self._reverse_at):
            if serial not in present:
                self._reverse_at.pop(serial, None)

        wanted = os.environ.get("PULSEDECK_SERIAL", "").strip()
        primary = next((d for d in authorized if d["serial"] == wanted), None) if wanted else None
        primary = primary or authorized[0]
        now = time.monotonic()
        device_states: list[dict[str, Any]] = []
        for device in authorized:
            serial = device["serial"]
            last_reverse = self._reverse_at.get(serial, 0.0)
            if last_reverse and now - last_reverse <= 2.0:
                reverse_ok = True
            else:
                reverse_ok = self._ensure_reverse(serial)
                if reverse_ok:
                    self._reverse_at[serial] = now
            if serial not in self._app_installed:
                code, pout, _perr = self._run(
                    ["-s", serial, "shell", "pm", "path", PACKAGE], timeout=8
                )
                self._app_installed[serial] = code == 0 and "package:" in pout
            installed = self._app_installed.get(serial, False)
            device_states.append(
                {
                    "serial": serial,
                    "model": device["model"] or serial,
                    "reverse": bool(reverse_ok),
                    "app_installed": bool(installed),
                }
            )
            if serial != self._serial:
                self.log(f"已连接设备 · {device['model'] or serial}（{serial}）")
            if self.open_app and reverse_ok and installed and serial not in self._opened:
                self._opened.add(serial)
                self._launch(serial)
            elif reverse_ok and not installed and serial not in self._opened:
                self._opened.add(serial)
                self.log("设备已连接 USB，但还没安装 PulseDeck App。请双击电脑上的 install.bat。")

        self._serial = primary["serial"]
        primary_state = next(
            (item for item in device_states if item["serial"] == self._serial),
            device_states[0],
        )
        all_reverse = all(item["reverse"] for item in device_states)
        self._set_state(
            connected=all_reverse,
            authorized=True,
            status="connected" if all_reverse else "reverse_failed",
            reverse=all_reverse,
            app_installed=bool(primary_state["app_installed"]),
            serial=self._serial,
            model=primary["model"] or self._serial,
            devices=device_states,
        )
        self._log_change()

    def _ensure_reverse(self, serial: str) -> bool:
        code, out, err = self._run(
            ["-s", serial, "reverse", f"tcp:{self.port}", f"tcp:{self.port}"], timeout=8
        )
        if code != 0:
            message = (err or out).strip()
            if "more than one" in message.lower():
                self.log("检测到多台设备，请只保留一台手机，或设置 PULSEDECK_SERIAL 环境变量")
            self._set_state(last_error=message[:240])
            return False
        code, out, _err = self._run(["-s", serial, "reverse", "--list"], timeout=8)
        return code == 0 and f"tcp:{self.port}" in out

    def _launch(self, serial: str) -> None:
        # Wake the screen and dismiss a simple keyguard first, like a dock would.
        self._run(["-s", serial, "shell", "input", "keyevent", "KEYCODE_WAKEUP"], timeout=6)
        self._run(["-s", serial, "shell", "wm", "dismiss-keyguard"], timeout=6)
        code, out, err = self._run(
            ["-s", serial, "shell", "am", "start", "-n", ACTIVITY], timeout=12
        )
        text = (out + err).strip()
        if code != 0 or "Error" in text or "Exception" in text:
            self.log(f"自动打开 App 失败: {text[:200]}")
        else:
            self.log("已自动打开手机上的 PulseDeck")

    def install_apk(self, apk: str) -> tuple[bool, str]:
        if not self.adb:
            return False, "未找到 adb"
        self._ensure_server()
        code, out, err = self._run(["devices"], timeout=8)
        devices = [d for d in parse_devices(out) if d["state"] == "device"]
        if not devices:
            return False, "没有检测到已授权的 USB 设备"
        serial = devices[0]["serial"]
        code, out, err = self._run(["-s", serial, "install", "-r", apk], timeout=180)
        text = (out + err).strip()
        return code == 0 and "Success" in text, text[-1500:]
