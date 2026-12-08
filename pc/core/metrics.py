"""Windows performance sampling for PulseDeck."""
from __future__ import annotations

import os
import platform
import socket
import subprocess
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any

import psutil

from .util import clamp, fmt_uptime, pct


def _windows_info() -> dict[str, str]:
    info = {
        "os": f"{platform.system()} {platform.release()}",
        "os_version": "",
        "cpu_model": platform.processor() or "CPU",
    }
    try:
        import winreg

        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion"
        ) as key:
            def read(name: str) -> str:
                try:
                    return str(winreg.QueryValueEx(key, name)[0])
                except OSError:
                    return ""

            product = read("ProductName")
            display = read("DisplayVersion")
            build = read("CurrentBuild")
            if product:
                try:
                    if int(build) >= 22000 and product.startswith("Windows 10"):
                        product = product.replace("Windows 10", "Windows 11", 1)
                except (TypeError, ValueError):
                    pass
                info["os"] = product
            if display or build:
                info["os_version"] = " · ".join(x for x in (display, f"Build {build}" if build else "") if x)
            edition = read("EditionID")
            if edition:
                info["edition"] = edition
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
        ) as key:
            model = str(winreg.QueryValueEx(key, "ProcessorNameString")[0]).strip()
            if model:
                info["cpu_model"] = " ".join(model.split())
    except Exception:
        pass
    return info


def _primary_ip() -> str:
    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(0.3)
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"
    finally:
        if sock:
            sock.close()


def _nvidia_smi_path() -> str | None:
    candidates = [
        Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "nvidia-smi.exe",
        Path(r"C:\Program Files\NVIDIA Corporation\NVSMI\nvidia-smi.exe"),
    ]
    for item in candidates:
        if item.exists():
            return str(item)
    return None


class MetricsCollector:
    """Collects one snapshot per second and keeps a short rolling history."""

    HISTORY = 90

    def __init__(self) -> None:
        self.start_ts = time.time()
        self.boot_ts = psutil.boot_time()
        self._win = _windows_info()
        self._ip = _primary_ip()
        self._cpu_name = self._win.get("cpu_model", "CPU")
        self._physical = psutil.cpu_count(logical=False) or 0
        self._logical = psutil.cpu_count(logical=True) or 0
        self._last_net = psutil.net_io_counters()
        self._last_disk = psutil.disk_io_counters()
        self._last_time = time.monotonic()
        self._slow_ts = 0.0
        self._slow_disk_ts = 0.0
        self._slow_volumes_ts = 0.0
        self._slow_temps_ts = 0.0
        self._slow_battery_ts = 0.0
        self._swap_cache = {"percent": 0.0, "used": 0, "total": 0}
        self._disk_cache = {"drive": "C:", "total": 0, "used": 0, "free": 0, "percent": 0}
        self._volumes_cache: list[dict] = []
        self._battery_cache: dict | None = None
        self._temps_cache: list[dict] = []
        self._proc_lock = threading.Lock()
        self._proc_count = len(psutil.pids())
        self._proc_sampled_at = 0
        self._top: list[dict] = []
        self._prev_proc_times: dict[int, tuple[float, float]] = {}
        self._proc_thread: threading.Thread | None = None
        self._latency_thread: threading.Thread | None = None
        self._latency_ms: int | None = None
        self._gpu: dict | None = None
        self._gpu_error = False
        self._nvidia = _nvidia_smi_path()
        self._stop = threading.Event()
        self._gpu_thread: threading.Thread | None = None
        self._history: dict[str, deque] = {
            "cpu": deque(maxlen=self.HISTORY),
            "ram": deque(maxlen=self.HISTORY),
            "down": deque(maxlen=self.HISTORY),
            "up": deque(maxlen=self.HISTORY),
            "gpu": deque(maxlen=self.HISTORY),
            "disk": deque(maxlen=self.HISTORY),
        }
        self._net_down_smooth = 0.0
        self._net_up_smooth = 0.0
        # Prime the counters so the first real sample is meaningful.
        psutil.cpu_percent(interval=None)
        psutil.cpu_percent(interval=None, percpu=True)
        self._refresh_gpu()

    # ---------------------------------------------------------------- lifecycle
    def start(self) -> None:
        if self._nvidia and not self._gpu_thread:
            self._gpu_thread = threading.Thread(target=self._gpu_loop, name="pulsedeck-gpu", daemon=True)
            self._gpu_thread.start()
        if not self._proc_thread:
            self._proc_thread = threading.Thread(target=self._process_loop, name="pulsedeck-procs", daemon=True)
            self._proc_thread.start()
        if not self._latency_thread:
            self._latency_thread = threading.Thread(target=self._latency_loop, name="pulsedeck-ping", daemon=True)
            self._latency_thread.start()

    def close(self) -> None:
        self._stop.set()

    # ------------------------------------------------------------------ helpers
    def _process_loop(self) -> None:
        while not self._stop.is_set():
            try:
                self._sample_processes()
            except Exception:
                pass
            if self._stop.wait(20.0):
                break

    def _gpu_loop(self) -> None:
        while not self._stop.wait(2.0):
            self._refresh_gpu()

    def _latency_loop(self) -> None:
        import socket

        while not self._stop.is_set():
            self._latency_ms = None
            for host, port in (("223.5.5.5", 443), ("1.1.1.1", 443)):
                started = time.perf_counter()
                sock = None
                try:
                    sock = socket.create_connection((host, port), timeout=1.2)
                    self._latency_ms = int(round((time.perf_counter() - started) * 1000))
                    break
                except Exception:
                    continue
                finally:
                    if sock:
                        try:
                            sock.close()
                        except OSError:
                            pass
            if self._stop.wait(15.0):
                break

    def _refresh_gpu(self) -> None:
        if not self._nvidia:
            return
        cmd = [
            self._nvidia,
            "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw,power.limit",
            "--format=csv,noheader,nounits",
        ]
        try:
            flags = 0
            if os.name == "nt":
                flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            out = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=2.5,
                creationflags=flags,
                encoding="utf-8",
                errors="replace",
            )
            if out.returncode != 0 or not out.stdout.strip():
                self._gpu_error = True
                return
            line = out.stdout.strip().splitlines()[0]
            parts = [part.strip() for part in line.split(",")]
            if len(parts) < 7:
                return

            def num(value: str) -> float | None:
                try:
                    n = float(value)
                    return n if n == n else None
                except (TypeError, ValueError):
                    return None

            # nvidia-smi reports memory in MiB; the UI expects bytes.
            mem_used_mib = num(parts[2])
            mem_total_mib = num(parts[3])
            mem_used = mem_used_mib * 1024 * 1024 if mem_used_mib is not None else None
            mem_total = mem_total_mib * 1024 * 1024 if mem_total_mib is not None else None
            self._gpu = {
                "name": parts[0],
                "usage": clamp(num(parts[1]) or 0, 0, 100),
                "mem_used": mem_used,
                "mem_total": mem_total,
                "mem_percent": pct(mem_used or 0, mem_total or 0),
                "temp": num(parts[4]),
                "power": num(parts[5]),
                "power_limit": num(parts[6]),
            }
            self._gpu_error = False
        except Exception:
            self._gpu_error = True

    def _sample_processes(self) -> None:
        """Runs off the event loop: enumerating Windows process handles is slow."""
        now = time.monotonic()
        rows: list[dict] = []
        seen: dict[int, tuple[float, float]] = {}
        logical = max(1, self._logical)
        try:
            iterator = psutil.process_iter(["pid", "name", "memory_info", "cpu_times"])
        except Exception:
            return
        for proc in iterator:
            try:
                info = proc.info
                pid = info.get("pid")
                if not pid:
                    continue
                name = info.get("name") or "?"
                if name.lower() in {"system idle process", "idle"}:
                    continue
                mem = info.get("memory_info")
                times = info.get("cpu_times")
                if not mem or not times:
                    continue
                total = float(times.user + times.system)
                previous = self._prev_proc_times.get(pid)
                cpu = 0.0
                if previous:
                    elapsed = max(0.5, now - previous[1])
                    cpu = max(0.0, (total - previous[0]) / elapsed / logical * 100.0)
                seen[pid] = (total, now)
                rows.append(
                    {
                        "pid": pid,
                        "name": name,
                        "cpu": round(clamp(cpu, 0, 100), 1),
                        "mem": int(mem.rss),
                    }
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        self._prev_proc_times = seen
        rows.sort(key=lambda item: (item["cpu"], item["mem"]), reverse=True)
        try:
            count = len(psutil.pids())
        except Exception:
            count = self._proc_count
        with self._proc_lock:
            self._top = rows[:40]
            self._proc_count = count
            self._proc_sampled_at = int(time.time() * 1000)

    def _disk_usage(self) -> dict:
        drive = os.environ.get("SystemDrive", "C:") + "\\"
        try:
            usage = psutil.disk_usage(drive)
            return {
                "drive": drive.rstrip("\\"),
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": round(usage.percent, 1),
            }
        except Exception:
            return {"drive": "C:", "total": 0, "used": 0, "free": 0, "percent": 0}

    def _disks(self) -> list[dict]:
        out: list[dict] = []
        try:
            for part in psutil.disk_partitions(all=False):
                if "cdrom" in (part.opts or "").lower() or not part.fstype:
                    continue
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                except OSError:
                    continue
                out.append(
                    {
                        "mount": part.mountpoint.rstrip("\\") or part.mountpoint,
                        "total": usage.total,
                        "used": usage.used,
                        "percent": round(usage.percent, 1),
                    }
                )
        except Exception:
            pass
        return out

    def _temperatures(self) -> list[dict]:
        result: list[dict] = []
        getter = getattr(psutil, "sensors_temperatures", None)
        if not getter:
            return result
        try:
            data = getter()
        except Exception:
            return result
        for chip, entries in (data or {}).items():
            for entry in entries:
                if entry.current is None:
                    continue
                result.append(
                    {
                        "chip": chip,
                        "label": entry.label or chip,
                        "current": round(entry.current, 1),
                        "high": entry.high,
                    }
                )
                if len(result) >= 6:
                    return result
        return result

    def _battery(self) -> dict | None:
        try:
            battery = psutil.sensors_battery()
            if not battery:
                return None
            return {
                "percent": round(battery.percent, 1),
                "plugged": bool(battery.power_plugged),
                "secsleft": battery.secsleft if battery.secsleft and battery.secsleft > 0 else None,
            }
        except Exception:
            return None

    def _volume(self) -> int:
        try:
            return int(round(psutil.cpu_percent(interval=None)))
        except Exception:
            return 0

    def _refresh_slow(self, now: float) -> None:
        """Expensive WMI/psutil calls are cached; the UI only needs 1 Hz freshness."""
        if now - self._slow_ts >= 10.0:
            self._slow_ts = now
            try:
                swap = psutil.swap_memory()
                self._swap_cache = {
                    "percent": round(swap.percent, 1),
                    "used": swap.used,
                    "total": swap.total,
                }
            except Exception:
                pass
        if now - self._slow_disk_ts >= 10.0:
            self._slow_disk_ts = now
            self._disk_cache = self._disk_usage()
        if now - self._slow_volumes_ts >= 60.0:
            self._slow_volumes_ts = now
            self._volumes_cache = self._disks()
        if now - self._slow_temps_ts >= 15.0:
            self._slow_temps_ts = now
            self._temps_cache = self._temperatures()
        if now - self._slow_battery_ts >= 15.0:
            self._slow_battery_ts = now
            self._battery_cache = self._battery()

    def _process_snapshot(self) -> dict:
        with self._proc_lock:
            return {
                "count": self._proc_count,
                "top": list(self._top),
                "sampled_at": self._proc_sampled_at,
            }

    # ------------------------------------------------------------------- sample
    def sample(self) -> dict[str, Any]:
        now = time.monotonic()
        dt = max(0.2, now - self._last_time)
        self._last_time = now

        self._refresh_slow(now)
        cpu = clamp(psutil.cpu_percent(interval=None), 0, 100)
        per_core = [round(clamp(v, 0, 100), 1) for v in psutil.cpu_percent(interval=None, percpu=True)]
        memory = psutil.virtual_memory()
        swap_percent = float(self._swap_cache.get("percent", 0.0))
        disk_usage = dict(self._disk_cache)
        net = psutil.net_io_counters()
        disk_io = psutil.disk_io_counters()

        down = max(0.0, (net.bytes_recv - self._last_net.bytes_recv) / dt) if net else 0
        up = max(0.0, (net.bytes_sent - self._last_net.bytes_sent) / dt) if net else 0
        disk_read = max(0.0, (disk_io.read_bytes - self._last_disk.read_bytes) / dt) if disk_io and self._last_disk else 0
        disk_write = max(0.0, (disk_io.write_bytes - self._last_disk.write_bytes) / dt) if disk_io and self._last_disk else 0
        self._last_net, self._last_disk = net, disk_io

        # Light exponential smoothing keeps the UI calm.
        self._net_down_smooth = down if self._net_down_smooth == 0 else self._net_down_smooth * 0.55 + down * 0.45
        self._net_up_smooth = up if self._net_up_smooth == 0 else self._net_up_smooth * 0.55 + up * 0.45

        cpu_freq = None
        try:
            freq = psutil.cpu_freq()
            cpu_freq = round(freq.current, 0) if freq and freq.current else None
        except Exception:
            pass

        temps = list(self._temps_cache)
        gpu_cpu_temp = None
        for item in temps:
            if "cpu" in (item["label"] + item["chip"]).lower() or "core" in item["label"].lower():
                gpu_cpu_temp = item["current"]
                break

        gpu = dict(self._gpu) if self._gpu else None
        history = self._history
        history["cpu"].append(round(cpu, 1))
        history["ram"].append(round(memory.percent, 1))
        history["down"].append(int(self._net_down_smooth))
        history["up"].append(int(self._net_up_smooth))
        history["gpu"].append(round(gpu["usage"], 1) if gpu else 0)
        history["disk"].append(round(disk_usage.get("percent", 0), 1))

        boot = psutil.boot_time()
        uptime = max(0, time.time() - boot)
        return {
            "ts": int(time.time() * 1000),
            "host": {
                "name": socket.gethostname(),
                "ip": self._ip,
                "os": self._win.get("os", platform.system()),
                "os_version": self._win.get("os_version", ""),
                "cpu": self._cpu_name,
                "cores": self._physical,
                "threads": self._logical,
                "uptime": fmt_uptime(uptime),
                "boot_ts": int(boot * 1000),
                "arch": platform.machine(),
            },
            "cpu": {
                "percent": round(cpu, 1),
                "per_core": per_core,
                "freq": cpu_freq,
                "temp": gpu_cpu_temp,
                "physical": self._physical,
                "logical": self._logical,
            },
            "memory": {
                "percent": round(memory.percent, 1),
                "used": memory.used,
                "total": memory.total,
                "available": memory.available,
                "swap_percent": round(swap_percent, 1),
            },
            "disk": {
                **disk_usage,
                "read_bps": int(disk_read),
                "write_bps": int(disk_write),
                "volumes": list(self._volumes_cache),
            },
            "net": {
                "down_bps": int(self._net_down_smooth),
                "up_bps": int(self._net_up_smooth),
                "total_recv": net.bytes_recv if net else 0,
                "total_sent": net.bytes_sent if net else 0,
                "latency_ms": self._latency_ms,
            },
            "gpu": gpu,
            "battery": self._battery_cache,
            "temps": temps,
            "processes": self._process_snapshot(),
            "history": {name: list(values) for name, values in history.items()},
        }
