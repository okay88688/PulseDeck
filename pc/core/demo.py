"""Deterministic demo data used by `start-demo.bat` and UI screenshots."""
from __future__ import annotations

import math
import random
import time
from pathlib import Path
from typing import Any

from .util import fmt_uptime

DEMO_PROCESSES = [
    ("chrome.exe", 12.4, 1_180_000_000),
    ("PulseDeck Host.exe", 6.1, 186_000_000),
    ("DeepSeek Harness.exe", 4.8, 770_000_000),
    ("explorer.exe", 3.8, 142_000_000),
    ("WeChat.exe", 3.2, 512_000_000),
    ("dwm.exe", 2.8, 308_000_000),
    ("Spotify.exe", 2.2, 318_000_000),
    ("Code.exe", 1.9, 512_000_000),
    ("msedge.exe", 1.7, 284_000_000),
    ("NVIDIA Overlay.exe", 1.5, 176_000_000),
    ("SearchHost.exe", 1.3, 122_000_000),
    ("StartMenuExperienceHost.exe", 1.1, 118_000_000),
    ("PhoneExperienceHost.exe", 1.0, 96_000_000),
    ("RuntimeBroker.exe", 0.9, 42_000_000),
    ("svchost.exe", 0.8, 74_000_000),
    ("ctfmon.exe", 0.7, 32_000_000),
    ("OneDrive.exe", 0.6, 94_000_000),
    ("Steam.exe", 0.5, 188_000_000),
    ("Discord.exe", 0.5, 233_000_000),
    ("WindowsTerminal.exe", 0.4, 88_000_000),
    ("ApplicationFrameHost.exe", 0.3, 36_000_000),
    ("WidgetService.exe", 0.2, 54_000_000),
    ("taskhostw.exe", 0.2, 23_000_000),
    ("conhost.exe", 0.1, 12_000_000),
]

DEMO_LYRICS = [
    (0.0, "晚风信号"),
    (12.0, "城市的灯 一盏一盏亮起"),
    (18.5, "把白天的噪音 折进抽屉"),
    (25.0, "我沿着江边 慢慢走"),
    (31.0, "耳机里循环着 没寄出的旋律"),
    (38.0, "晚风发来 一段加密信号"),
    (44.5, "频率刚好 对上我的心跳"),
    (51.0, "如果你也 还没睡着"),
    (57.0, "就把窗户 打开一条小缝"),
    (64.0, "让风替我 说一句晚安"),
    (71.0, "让月亮替我 多看你一眼"),
    (78.0, "所有没说出口的"),
    (84.0, "都交给今晚的晚风"),
    (92.0, "街角的便利店 还亮着"),
    (99.0, "关东煮冒着 小小的热气"),
    (106.0, "我买了两罐 冰镇汽水"),
    (112.0, "一罐给你 一罐留给明天"),
    (120.0, "晚风发来 一段加密信号"),
    (127.0, "频率刚好 对上我的心跳"),
    (134.0, "如果你也 还没睡着"),
    (140.0, "就把窗户 打开一条小缝"),
    (148.0, "让风替我 说一句晚安"),
    (155.0, "让月亮替我 多看你一眼"),
    (162.0, "所有没说出口的"),
    (169.0, "都交给今晚的晚风"),
    (178.0, "城市在后退 星星在靠近"),
    (186.0, "这一刻 不需要目的地"),
    (194.0, "把音量 再调大一点"),
    (201.0, "让整个夜晚 都听见"),
    (210.0, "让风替我 说一句晚安"),
    (218.0, "让月光 落在你的窗台"),
    (226.0, "所有没说出口的"),
    (232.0, "都交给今晚的晚风"),
]


class DemoMetrics:
    HISTORY = 90

    def __init__(self) -> None:
        self._started_at = time.time()
        self.tick = 0
        self._rng = random.Random(7)
        self._history: dict[str, list] = {k: [] for k in ("cpu", "ram", "down", "up", "gpu", "disk")}
        for i in range(self.HISTORY):
            self._history["cpu"].append(self._cpu_at(i - self.HISTORY))
            self._history["ram"].append(round(58 + math.sin(i / 9) * 4, 1))
            self._history["down"].append(int(2_400_000 + math.sin(i / 5) * 1_200_000))
            self._history["up"].append(int(240_000 + math.sin(i / 7) * 120_000))
            self._history["gpu"].append(round(24 + math.sin(i / 6) * 12, 1))
            self._history["disk"].append(round(67 + math.sin(i / 10) * 1.5, 1))

    def _cpu_at(self, offset: float = 0) -> float:
        t = (self.tick + offset) / 8
        base = 38 + math.sin(t) * 18 + math.sin(t * 0.31) * 9
        return round(max(5, min(96, base + self._rng.uniform(-3, 3))), 1)

    def start(self) -> None:
        pass

    def close(self) -> None:
        pass

    def sample(self) -> dict[str, Any]:
        self.tick += 1
        t = self.tick / 8
        cpu = self._cpu_at()
        ram = round(61 + math.sin(t * 0.32) * 7, 1)
        gpu_usage = round(max(8, min(92, 33 + math.sin(t * 0.55) * 21 + self._rng.uniform(-2, 2))), 1)
        down = int(4_200_000 + math.sin(t * 0.6) * 3_100_000 + self._rng.uniform(0, 600_000))
        up = int(380_000 + math.sin(t * 0.8) * 240_000 + self._rng.uniform(0, 80_000))
        cpu_temp = round(53 + math.sin(t * 0.4) * 4, 1)
        for key, value in (("cpu", cpu), ("ram", ram), ("down", down), ("up", up), ("gpu", gpu_usage), ("disk", 68.0)):
            hist = self._history[key]
            hist.append(value)
            del hist[:-self.HISTORY]
        per_core = [round(max(4, min(99, cpu + math.sin(t + i * 0.7) * 22 + self._rng.uniform(-4, 4))), 1) for i in range(12)]
        memory_total = 32 * 1024**3
        memory_used = int(memory_total * ram / 100)
        top = [
            {"pid": 5180 + i * 37, "name": name, "cpu": cpu, "mem": mem}
            for i, (name, cpu, mem) in enumerate(DEMO_PROCESSES)
        ]
        return {
            "ts": int(time.time() * 1000),
            "host": {
                "name": "NIGHT-DESK",
                "ip": "192.168.1.42",
                "os": "Windows 11 Pro",
                "os_version": "24H2 · Build 26100",
                "cpu": "Intel Core i7-13700H",
                "cores": 14,
                "threads": 20,
                "uptime": fmt_uptime(3 * 86400 + 7 * 3600 + 24 * 60),
                "boot_ts": int((time.time() - 3 * 86400) * 1000),
                "arch": "AMD64",
            },
            "cpu": {
                "percent": cpu,
                "per_core": per_core,
                "freq": 3280,
                "temp": cpu_temp,
                "physical": 14,
                "logical": 20,
            },
            "memory": {
                "percent": ram,
                "used": memory_used,
                "total": memory_total,
                "available": memory_total - memory_used,
                "swap_percent": 18.0,
            },
            "disk": {
                "drive": "C:",
                "total": 1024 * 1024**3,
                "used": int(1024 * 1024**3 * 0.68),
                "free": int(1024 * 1024**3 * 0.32),
                "percent": 68.0,
                "read_bps": 48_000_000,
                "write_bps": 12_000_000,
                "volumes": [
                    {"mount": "C:", "total": 1024 * 1024**3, "used": int(1024 * 1024**3 * 0.68), "percent": 68.0},
                    {"mount": "D:", "total": 2048 * 1024**3, "used": int(2048 * 1024**3 * 0.44), "percent": 44.0},
                ],
            },
            "net": {
                "down_bps": down,
                "up_bps": up,
                "total_recv": 8_812_000_000_000,
                "total_sent": 712_000_000_000,
                "latency_ms": 18,
            },
            "gpu": {
                "name": "NVIDIA GeForce RTX 4060 Laptop GPU",
                "usage": gpu_usage,
                "mem_used": 3.4 * 1024**3,
                "mem_total": 8 * 1024**3,
                "mem_percent": 42.5,
                "temp": round(61 + math.sin(t * 0.5) * 4, 1),
                "power": 74.2,
                "power_limit": 115.0,
            },
            "battery": {"percent": 86.0, "plugged": True, "secsleft": None},
            "temps": [{"chip": "demo", "label": "CPU Package", "current": cpu_temp, "high": 95}],
            "processes": {
                "count": 238,
                "top": top,
                "sampled_at": int(time.time() * 1000),
            },
            "history": {k: list(v) for k, v in self._history.items()},
        }


class DemoMedia:
    def __init__(self, art_dir: Path) -> None:
        self.art_path = art_dir / "demo.png"
        self.started = time.time() - 73
        self.playing = True
        self.position = 73.0
        self.duration = 236.0
        self.key = "demo"
        self.sequence = 0
        self._last = time.time()

    async def start(self) -> None:
        pass

    async def snapshot(self) -> dict[str, Any]:
        now = time.time()
        delta = max(0.0, now - self._last)
        self._last = now
        if self.playing:
            self.position += delta
            if self.position >= self.duration:
                self.position = 0.0
                self.sequence += 1
        return {
            "active": True,
            "playing": self.playing,
            "title": "晚风信号",
            "artist": "脉冲乐队",
            "album": "Night Drive",
            "source": "demo",
            "source_label": "演示模式",
            "position": round(self.position, 2),
            "duration": self.duration,
            "key": self.key,
            "art": "demo",
            "can_play": True,
            "can_pause": True,
            "can_next": True,
            "can_prev": True,
            "can_seek": True,
            "audio": "",
            "demo": True,
        }

    async def command(self, action: str, value: Any = None) -> dict[str, Any]:
        if action == "play":
            self.playing = True
        elif action == "pause":
            self.playing = False
        elif action == "toggle":
            self.playing = not self.playing
        elif action in {"next", "previous"}:
            self.position = 0.0
            self.playing = True
            self.sequence += 1
        elif action == "seek":
            self.position = max(0.0, min(self.duration, float(value or 0)))
        else:
            return {"ok": False, "error": f"未知操作 {action}"}
        return {"ok": True, "action": action}

    def art_response(self, key: str) -> tuple[bytes, str] | None:
        if key != "demo" or not self.art_path.exists():
            return None
        return self.art_path.read_bytes(), "image/png"

    async def artwork(self, key: str):
        return self.art_response(key)

    def lyrics(self) -> dict[str, Any]:
        return {
            "status": "ready",
            "synced": True,
            "lines": [{"t": t, "text": text} for t, text in DEMO_LYRICS],
            "plain": "\n".join(text for _t, text in DEMO_LYRICS),
            "instrumental": False,
            "matched": {
                "title": "晚风信号",
                "artist": "脉冲乐队",
                "album": "Night Drive",
                "duration": 236,
            },
            "cached": False,
        }
