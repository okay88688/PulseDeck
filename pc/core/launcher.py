"""User-curated quick-launch list built from Windows Start Menu shortcuts."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import threading
from pathlib import Path
from typing import Any, Callable

LogFn = Callable[[str], None]


class LauncherManager:
    MAX_APPS = 240

    def __init__(self, data_dir: Path, log: LogFn | None = None) -> None:
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = data_dir / "launcher.json"
        self.log = log or (lambda _msg: None)
        self._lock = threading.Lock()
        self._apps: dict[str, dict[str, Any]] = {}
        self._selected: list[str] = []
        self._load_selection()
        self.refresh()

    # ------------------------------------------------------------------ discovery
    def _start_menu_dirs(self) -> list[Path]:
        dirs: list[Path] = []
        appdata = os.environ.get("APPDATA")
        programdata = os.environ.get("PROGRAMDATA")
        if appdata:
            dirs.append(Path(appdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs")
        if programdata:
            dirs.append(Path(programdata) / "Microsoft" / "Windows" / "Start Menu" / "Programs")
        return [p for p in dirs if p.is_dir()]

    @staticmethod
    def _skip_name(name: str) -> bool:
        lower = name.lower()
        bad = (
            "uninstall", "卸载", "readme", "read me", "帮助", "help",
            "documentation", "文档", "website", "官网", "manual", "license",
        )
        return not name or any(word in lower for word in bad)

    def _discover(self) -> dict[str, dict[str, Any]]:
        found: dict[str, dict[str, Any]] = {}
        seen_names: set[str] = set()
        for index, root in enumerate(self._start_menu_dirs()):
            try:
                paths = list(root.rglob("*.lnk")) + list(root.rglob("*.exe"))
            except OSError:
                continue
            for path in sorted(paths, key=lambda p: p.name.lower()):
                if len(found) >= self.MAX_APPS:
                    break
                try:
                    name = path.stem.strip()
                    if self._skip_name(name) or len(name) > 60:
                        continue
                    key = name.casefold()
                    if key in seen_names:
                        continue
                    if not path.is_file():
                        continue
                    source = "用户" if index == 0 else "公共"
                    digest = hashlib.sha1(str(path).casefold().encode("utf-8", "ignore")).hexdigest()[:12]
                    app_id = "a" + digest
                    found[app_id] = {
                        "id": app_id,
                        "name": name,
                        "source": source,
                        "path": str(path),
                    }
                    seen_names.add(key)
                except OSError:
                    continue
        # A couple of useful built-ins that are not always in Start Menu.
        builtins = [
            ("文件资源管理器", "explorer.exe"),
            ("记事本", "notepad.exe"),
        ]
        for name, command in builtins:
            key = name.casefold()
            if key in seen_names:
                continue
            digest = hashlib.sha1(command.casefold().encode("utf-8")).hexdigest()[:12]
            found["a" + digest] = {
                "id": "a" + digest,
                "name": name,
                "source": "系统",
                "command": command,
            }
            seen_names.add(key)
        return found

    def refresh(self) -> None:
        with self._lock:
            previous = self._selected
            self._apps = self._discover()
            valid = [item for item in previous if item in self._apps]
            if not valid and self._apps:
                valid = self._default_selection()
            self._selected = valid
            self._save_selection()

    def _default_selection(self) -> list[str]:
        preferred = (
            "chrome", "edge", "code", "visual studio code", "wechat", "微信",
            "qq", "spotify", "steam", "notepad", "记事本", "文件资源管理器",
        )
        picked: list[str] = []
        for app in self._apps.values():
            name = app["name"].casefold()
            if any(word in name for word in preferred):
                picked.append(app["id"])
            if len(picked) >= 6:
                break
        if not picked:
            picked = [app["id"] for app in list(self._apps.values())[:6]]
        return picked

    # --------------------------------------------------------------------- state
    def _load_selection(self) -> None:
        try:
            data = json.loads(self.config_path.read_text(encoding="utf-8"))
            raw = data.get("selected") if isinstance(data, dict) else []
            self._selected = [str(item) for item in raw if isinstance(item, str)]
        except Exception:
            self._selected = []

    def _save_selection(self) -> None:
        try:
            self.config_path.write_text(
                json.dumps({"selected": self._selected}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as exc:
            self.log(f"保存快捷启动配置失败: {exc!r}")

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            apps = [
                {
                    "id": app["id"],
                    "name": app["name"],
                    "source": app.get("source", ""),
                    "icon": f"/api/icon/launcher/{app['id']}",
                }
                for app in sorted(self._apps.values(), key=lambda item: item["name"].casefold())
            ]
            selected = [item for item in self._selected if item in self._apps]
            return {"apps": apps, "selected": selected}

    def icon_source(self, app_id: str) -> str | None:
        with self._lock:
            app = self._apps.get(app_id)
            if not app:
                return None
            path = app.get("path")
            command = app.get("command")
        if path and Path(path).is_file():
            return path
        if command:
            found = shutil.which(command)
            if found:
                return found
            candidate = Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32" / command
            if candidate.is_file():
                return str(candidate)
        return None

    def toggle(self, app_id: str) -> tuple[bool, str, list[str]]:
        with self._lock:
            if app_id not in self._apps:
                return False, "应用不存在", list(self._selected)
            if app_id in self._selected:
                self._selected.remove(app_id)
                message = "已从快捷启动移除"
            else:
                self._selected.append(app_id)
                message = "已添加到快捷启动"
            self._save_selection()
            return True, message, list(self._selected)

    def launch(self, app_id: str) -> tuple[bool, str]:
        with self._lock:
            app = self._apps.get(app_id)
            if not app:
                return False, "应用不存在"
            name = app["name"]
            command = app.get("command")
            path = app.get("path")
        try:
            if command:
                subprocess.Popen([command], close_fds=True)
            elif path:
                os.startfile(path)  # type: ignore[attr-defined]
            else:
                return False, "应用路径无效"
        except Exception as exc:
            self.log(f"启动应用失败: {name} · {exc!r}")
            return False, f"启动 {name} 失败"
        self.log(f"手机启动电脑应用: {name}")
        return True, f"正在启动 {name}"


class DemoLauncher:
    def __init__(self) -> None:
        self._apps = [
            {"id": "a1", "name": "Google Chrome", "source": "用户"},
            {"id": "a2", "name": "Microsoft Edge", "source": "公共"},
            {"id": "a3", "name": "Visual Studio Code", "source": "用户"},
            {"id": "a4", "name": "微信", "source": "用户"},
            {"id": "a5", "name": "Spotify", "source": "公共"},
            {"id": "a6", "name": "文件资源管理器", "source": "系统"},
            {"id": "a7", "name": "Steam", "source": "公共"},
            {"id": "a8", "name": "记事本", "source": "系统"},
            {"id": "a9", "name": "QQ音乐", "source": "用户"},
            {"id": "a10", "name": "Notion", "source": "用户"},
        ]
        self._selected = ["a1", "a2", "a3", "a4", "a5", "a6"]

    def snapshot(self) -> dict[str, Any]:
        return {"apps": list(self._apps), "selected": list(self._selected)}

    def icon_source(self, app_id: str) -> str | None:
        with self._lock:
            app = self._apps.get(app_id)
            if not app:
                return None
            path = app.get("path")
            command = app.get("command")
        if path and Path(path).is_file():
            return path
        if command:
            found = shutil.which(command)
            if found:
                return found
            candidate = Path(os.environ.get("WINDIR", r"C:\Windows")) / "System32" / command
            if candidate.is_file():
                return str(candidate)
        return None

    def toggle(self, app_id: str) -> tuple[bool, str, list[str]]:
        if app_id not in {app["id"] for app in self._apps}:
            return False, "应用不存在", list(self._selected)
        if app_id in self._selected:
            self._selected.remove(app_id)
            message = "已从快捷启动移除"
        else:
            self._selected.append(app_id)
            message = "已添加到快捷启动"
        return True, message, list(self._selected)

    def icon_source(self, app_id: str) -> str | None:
        return None

    def launch(self, app_id: str) -> tuple[bool, str]:
        app = next((item for item in self._apps if item["id"] == app_id), None)
        if not app:
            return False, "应用不存在"
        return True, f"演示模式：正在启动 {app['name']}"

    def refresh(self) -> None:
        return
