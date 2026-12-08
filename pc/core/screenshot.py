"""Capture the Windows desktop for the phone's "PC screen" card.

Everything happens on the PC; the PNG travels over the USB loopback channel and
is never uploaded anywhere. The last few captures are kept in ``data/screens``.
"""
from __future__ import annotations

import ctypes
import math
import re
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

MAX_WIDTH = 2560
KEEP_FILES = 24
NAME_RE = re.compile(r"^shot-[0-9A-Za-z-]+\.png$")


def ensure_dpi_aware() -> None:
    """Make ImageGrab see the real virtual desktop on scaled displays."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # per-monitor v2
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


class ScreenshotService:
    def __init__(
        self,
        out_dir: Path,
        log: Callable[[str], None] | None = None,
        demo: bool = False,
    ) -> None:
        self.out_dir = out_dir
        self.log = log or (lambda _message: None)
        self.demo = demo
        self._lock = threading.Lock()
        self._last_at = 0.0
        self._last: dict[str, Any] | None = None

    def capture(self) -> dict[str, Any]:
        with self._lock:
            now = time.monotonic()
            if self._last and now - self._last_at < 0.8:
                return self._last
            self.out_dir.mkdir(parents=True, exist_ok=True)
            try:
                from PIL import Image
            except Exception as exc:  # pragma: no cover - dependency guard
                raise RuntimeError("Pillow 不可用，无法截屏") from exc

            if self.demo:
                image = _demo_desktop()
            else:
                from PIL import ImageGrab
                image = ImageGrab.grab(all_screens=True)
                if image.mode != "RGB":
                    image = image.convert("RGB")
                if image.width > MAX_WIDTH:
                    ratio = MAX_WIDTH / image.width
                    image = image.resize((MAX_WIDTH, max(1, round(image.height * ratio))), Image.LANCZOS)

            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            name = f"shot-{stamp}.png"
            path = self.out_dir / name
            index = 2
            while path.exists():
                name = f"shot-{stamp}-{index}.png"
                path = self.out_dir / name
                index += 1
            image.save(path, format="PNG", optimize=True)
            info: dict[str, Any] = {
                "path": path,
                "name": name,
                "width": image.width,
                "height": image.height,
                "bytes": path.stat().st_size,
                "at": int(time.time() * 1000),
            }
            self._last = info
            self._last_at = now
            self._prune()
            return info

    def file(self, name: str) -> Path | None:
        if not name or name != Path(name).name or not NAME_RE.match(name):
            return None
        try:
            path = (self.out_dir / name).resolve()
        except OSError:
            return None
        if path.parent != self.out_dir.resolve() or not path.is_file():
            return None
        return path

    def _prune(self) -> None:
        try:
            files = sorted(
                self.out_dir.glob("shot-*.png"),
                key=lambda item: item.stat().st_mtime,
                reverse=True,
            )
        except OSError:
            return
        for stale in files[KEEP_FILES:]:
            try:
                stale.unlink()
            except OSError:
                pass


def _demo_desktop():
    """Draw a believable fake desktop so demo mode can show this feature."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    width, height = 1600, 900
    image = Image.new("RGB", (width, height), "#070d12")
    draw = ImageDraw.Draw(image)
    top, bottom = (7, 13, 19), (10, 24, 32)
    for y in range(height):
        ratio = y / height
        draw.line(
            [(0, y), (width, y)],
            fill=tuple(round(a + (b - a) * ratio) for a, b in zip(top, bottom)),
        )

    glow = Image.new("RGB", (width, height), "#000000")
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse([-180, -240, 640, 440], fill=(11, 66, 55))
    glow_draw.ellipse([1080, 520, 1820, 1120], fill=(18, 34, 72))
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    image = Image.blend(image, glow, 0.55)
    draw = ImageDraw.Draw(image)

    def font(size: int, bold: bool = False):
        names = (
            ["msyhbd.ttc", "msyh.ttc", "simhei.ttf", "segoeui.ttf"]
            if bold
            else ["msyh.ttc", "msyh.ttf", "simhei.ttf", "segoeui.ttf"]
        )
        for name in names:
            path = Path(r"C:\Windows\Fonts") / name
            try:
                if path.is_file():
                    return ImageFont.truetype(str(path), size)
            except OSError:
                continue
        return ImageFont.load_default()

    f_tiny = font(14)
    f_small = font(16)
    f_body = font(18)
    f_head = font(24, True)
    f_big = font(46, True)
    f_brand = font(22, True)
    mint = (107, 245, 200)
    muted = (112, 130, 138)
    ink = (235, 245, 242)
    line = (27, 44, 54)
    card = (13, 24, 32)

    def rounded(box, radius, fill, outline=None, width=1):
        draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

    # little desktop icons on the left
    for index in range(6):
        y = 130 + index * 92
        rounded((46, y, 98, y + 52), 13, (16, 30, 38), (30, 52, 62))
        draw.ellipse([64, y + 14, 80, y + 30], fill=mint if index == 0 else (56, 78, 88))
        draw.line([(60, y + 40), (84, y + 40)], fill=(48, 66, 76), width=2)

    # back window
    rounded((700, 300, 1500, 760), 16, (9, 17, 23), line)
    rounded((700, 300, 1500, 350), 16, (12, 23, 30), line)
    draw.text((728, 316), "文件传输助手", font=f_small, fill=muted)

    # main window
    rounded((250, 100, 1250, 760), 18, (9, 17, 23), line)
    rounded((250, 100, 1250, 156), 18, (12, 24, 31), line)
    for offset, color in ((0, (255, 107, 107)), (22, (255, 201, 120)), (44, (107, 245, 200))):
        draw.ellipse([278 + offset, 122, 290 + offset, 134], fill=color)
    draw.text((352, 116), "PulseDeck · 演示桌面", font=f_head, fill=ink)
    draw.text((1160, 120), "10:24", font=f_small, fill=muted)

    # sidebar
    draw.rectangle([250, 156, 496, 760], fill=(8, 15, 20))
    draw.line([(496, 156), (496, 760)], fill=line, width=1)
    for index, label in enumerate(("概览", "歌词", "性能", "进程", "工具")):
        y = 186 + index * 82
        if index == 0:
            rounded((272, y, 474, y + 60), 12, (18, 46, 40), (34, 76, 66))
        draw.ellipse([292, y + 22, 310, y + 40], fill=mint if index == 0 else (52, 74, 84))
        draw.text((326, y + 18), label, font=f_body, fill=ink if index == 0 else muted)

    # content title
    draw.text((540, 182), "此刻的电脑", font=f_brand, fill=ink)
    draw.text((540, 218), "演示数据 · 每 1 秒刷新", font=f_tiny, fill=muted)

    # stat cards
    stats = (
        ("CPU", "37%", "2.9 GHz", 0.37, mint),
        ("内存", "52%", "16.4 / 32 GB", 0.52, (127, 179, 255)),
        ("网络", "8.4 MB/s", "↑ 640 KB/s", 0.64, (255, 201, 120)),
        ("显卡", "46%", "58°C", 0.46, (183, 166, 255)),
    )
    for index, (label, value, foot, ratio, color) in enumerate(stats):
        left = 540 + (index % 2) * 350
        top_y = 254 + (index // 2) * 156
        rounded((left, top_y, left + 328, top_y + 138), 16, card, line)
        draw.text((left + 22, top_y + 16), label, font=f_small, fill=muted)
        draw.text((left + 22, top_y + 42), value, font=f_big, fill=ink)
        draw.text((left + 22, top_y + 98), foot, font=f_tiny, fill=muted)
        rounded((left + 22, top_y + 118, left + 306, top_y + 123), 2, (24, 42, 52))
        rounded((left + 22, top_y + 118, left + 22 + round(284 * ratio), top_y + 123), 2, color)

    # bottom chart
    rounded((540, 574, 1216, 730), 16, card, line)
    draw.text((562, 592), "负载走势 · 最近 90 秒", font=f_small, fill=muted)
    points = []
    for step in range(60):
        px = 570 + step * 10.7
        py = 700 - (math.sin(step * 0.35) * 16 + math.sin(step * 0.11) * 10 + 30)
        points.append((px, py))
    draw.line(points, fill=mint, width=3)

    # taskbar
    draw.rectangle([0, 842, width, height], fill=(6, 12, 17))
    draw.line([(0, 842), (width, 842)], fill=line, width=1)
    rounded((686, 858, 914, 894), 10, (13, 25, 33), line)
    draw.ellipse([700, 868, 716, 884], fill=mint)
    draw.text((728, 862), "搜索", font=f_tiny, fill=muted)
    for index in range(5):
        x = 940 + index * 44
        rounded((x, 860, x + 28, 888), 7, (22, 38, 47), (36, 56, 66))

    draw.text((1320, 862), "演示画面 · 非真实屏幕", font=f_tiny, fill=(74, 92, 100))
    return image

