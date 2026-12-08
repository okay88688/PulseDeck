"""Small shared helpers for the PulseDeck PC agent."""
from __future__ import annotations

import math
import re
import time
from datetime import datetime
from pathlib import Path

LRC_TIME_RE = re.compile(r"\[(\d{1,3}):(\d{1,2})(?:[.:](\d{1,3}))?\]")


def now_ms() -> int:
    return int(time.time() * 1000)


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def human_bytes(n: float | int | None) -> str:
    if n is None:
        return "--"
    n = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(n) < 1024 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def human_rate(n: float | int | None) -> str:
    if n is None:
        return "--"
    n = float(n)
    if n < 1024:
        return f"{n:.0f} B/s"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KB/s"
    return f"{n / 1024 / 1024:.2f} MB/s"


def fmt_uptime(seconds: float | int | None) -> str:
    if not seconds:
        return "--"
    seconds = int(seconds)
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes = rem // 60
    if days:
        return f"{days} 天 {hours} 小时"
    if hours:
        return f"{hours} 小时 {minutes} 分"
    return f"{minutes} 分钟"


def parse_lrc(text: str | None) -> list[dict]:
    """Parse LRC into a sorted list of {t, text}. Multiple tags per line supported."""
    if not text:
        return []
    rows: list[dict] = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        raw = raw.strip()
        if not raw:
            continue
        matches = list(LRC_TIME_RE.finditer(raw))
        if not matches:
            continue
        content = LRC_TIME_RE.sub("", raw).strip()
        if not content:
            continue
        for match in matches:
            minutes = int(match.group(1))
            seconds = int(match.group(2))
            frac = match.group(3) or "0"
            if len(frac) == 1:
                millis = int(frac) * 100
            elif len(frac) == 2:
                millis = int(frac) * 10
            else:
                millis = int(frac[:3])
            t = minutes * 60 + seconds + millis / 1000.0
            rows.append({"t": round(t, 3), "text": content})
    rows.sort(key=lambda item: item["t"])
    # collapse exact duplicate timestamps/text (common in bilingual LRC)
    out: list[dict] = []
    for row in rows:
        if out and abs(out[-1]["t"] - row["t"]) < 0.001 and out[-1]["text"] == row["text"]:
            continue
        out.append(row)
    return out


def safe_filename(name: str | None, fallback: str = "upload.bin") -> str:
    if not name:
        return fallback
    name = name.replace("\\", "/").split("/")[-1]
    name = re.sub(r"[\x00-\x1f<>:\"|?*]", "_", name).strip().strip(".")
    if not name or name in {".", ".."}:
        return fallback
    if len(name) > 160:
        stem, dot, ext = name.rpartition(".")
        if dot and len(ext) <= 12:
            name = stem[: 160 - len(ext) - 1] + "." + ext
        else:
            name = name[:160]
    return name


def unique_path(directory: Path, filename: str) -> Path:
    candidate = directory / filename
    if not candidate.exists():
        return candidate
    stem = candidate.stem
    suffix = candidate.suffix
    for i in range(2, 1000):
        candidate = directory / f"{stem} ({i}){suffix}"
        if not candidate.exists():
            return candidate
    return directory / f"{stem}-{int(time.time())}{suffix}"


def local_time_label(ts: float | None = None) -> str:
    dt = datetime.fromtimestamp(ts) if ts else datetime.now()
    return dt.strftime("%H:%M")


def aesthetic_number(value: float | int | None) -> str:
    """Small helper used by demo mode to keep numbers in a pleasant range."""
    if value is None:
        return "--"
    return str(int(round(value)))


def pct(part: float, total: float) -> float:
    if not total:
        return 0.0
    return clamp(part / total * 100.0, 0.0, 100.0)


def wave(t: float, period: float = 30.0, low: float = 0.0, high: float = 1.0) -> float:
    x = (math.sin(2 * math.pi * t / period) + 1) / 2
    return low + (high - low) * x
