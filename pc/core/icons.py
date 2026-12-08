"""Windows shell icon extraction and disk cache for PulseDeck."""
from __future__ import annotations

import ctypes
import hashlib
import os
import threading
from ctypes import wintypes
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except Exception:  # Pillow is optional; the app falls back to letter tiles.
    Image = None

try:
    import psutil
except Exception:  # pragma: no cover
    psutil = None

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
shell32 = ctypes.windll.shell32

SHGFI_ICON = 0x000000100
SHGFI_LARGEICON = 0x000000000
SHGFI_SYSICONINDEX = 0x00004000
SHIL_JUMBO = 4
ILD_TRANSPARENT = 1
DIB_RGB_COLORS = 0

user32.GetIconInfo.argtypes = [wintypes.HICON, ctypes.c_void_p]
user32.GetIconInfo.restype = wintypes.BOOL
user32.DestroyIcon.argtypes = [wintypes.HICON]
user32.GetDC.argtypes = [wintypes.HWND]
user32.GetDC.restype = wintypes.HDC
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.GetObjectW.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p]
gdi32.GetDIBits.argtypes = [
    wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT,
    ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT,
]
gdi32.DeleteObject.argtypes = [wintypes.HANDLE]
shell32.SHGetFileInfoW.argtypes = [
    wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p, wintypes.UINT, wintypes.UINT,
]
shell32.SHGetFileInfoW.restype = ctypes.c_size_t
shell32.SHDefExtractIconW.argtypes = [
    wintypes.LPCWSTR, ctypes.c_int, wintypes.UINT,
    ctypes.POINTER(wintypes.HICON), ctypes.POINTER(wintypes.HICON), wintypes.UINT,
]
shell32.SHDefExtractIconW.restype = ctypes.c_long


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


_IID_IIMAGELIST = _GUID(
    0x46EB5926, 0x582E, 0x4017,
    (ctypes.c_ubyte * 8)(0x9F, 0xDF, 0xE8, 0x99, 0x8D, 0xAA, 0x09, 0x50),
)
shell32.SHGetImageList.argtypes = [
    ctypes.c_int, ctypes.POINTER(_GUID), ctypes.POINTER(ctypes.c_void_p)
]
shell32.SHGetImageList.restype = ctypes.c_long


class _ICONINFO(ctypes.Structure):
    _fields_ = [
        ("fIcon", wintypes.BOOL),
        ("xHotspot", wintypes.DWORD),
        ("yHotspot", wintypes.DWORD),
        ("hbmMask", wintypes.HBITMAP),
        ("hbmColor", wintypes.HBITMAP),
    ]


class _BITMAP(ctypes.Structure):
    _fields_ = [
        ("bmType", wintypes.LONG),
        ("bmWidth", wintypes.LONG),
        ("bmHeight", wintypes.LONG),
        ("bmWidthBytes", wintypes.LONG),
        ("bmPlanes", wintypes.WORD),
        ("bmBitsPixel", wintypes.WORD),
        ("bmBits", wintypes.LPVOID),
    ]


class _BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class _SHFILEINFO(ctypes.Structure):
    _fields_ = [
        ("hIcon", wintypes.HICON),
        ("iIcon", ctypes.c_int),
        ("dwAttributes", wintypes.DWORD),
        ("szDisplayName", wintypes.WCHAR * 260),
        ("szTypeName", wintypes.WCHAR * 80),
    ]


def _hicon_to_image(hicon: int) -> Image.Image | None:
    if Image is None or not hicon:
        return None
    info = _ICONINFO()
    if not user32.GetIconInfo(hicon, ctypes.byref(info)):
        return None
    hdc = user32.GetDC(None)
    mem = gdi32.CreateCompatibleDC(hdc)
    image = None
    try:
        if not info.hbmColor:
            return None
        bmp = _BITMAP()
        if not gdi32.GetObjectW(info.hbmColor, ctypes.sizeof(bmp), ctypes.byref(bmp)):
            return None
        width, height = int(bmp.bmWidth), int(bmp.bmHeight)
        if width <= 0 or height <= 0 or width > 256 or height > 256:
            return None
        bmi = _BITMAPINFOHEADER()
        bmi.biSize = ctypes.sizeof(_BITMAPINFOHEADER)
        bmi.biWidth = width
        bmi.biHeight = -height
        bmi.biPlanes = 1
        bmi.biBitCount = 32
        bmi.biCompression = 0
        bmi.biSizeImage = width * height * 4
        buf = ctypes.create_string_buffer(width * height * 4)
        copied = gdi32.GetDIBits(mem, info.hbmColor, 0, height, buf, ctypes.byref(bmi), DIB_RGB_COLORS)
        if not copied:
            return None
        image = Image.frombuffer("RGBA", (width, height), buf, "raw", "BGRA", 0, 1).copy()
        alpha = image.getchannel("A")
        if alpha.getextrema()[1] == 0:
            image.putalpha(255)
        return image
    finally:
        if info.hbmColor:
            gdi32.DeleteObject(info.hbmColor)
        if info.hbmMask:
            gdi32.DeleteObject(info.hbmMask)
        if mem:
            gdi32.DeleteDC(mem)
        if hdc:
            user32.ReleaseDC(None, hdc)


def _jumbo_icon(path: Path) -> Image.Image | None:
    """Return the shell's 256px base icon, without the shortcut overlay."""
    info = _SHFILEINFO()
    try:
        result = shell32.SHGetFileInfoW(
            str(path), 0, ctypes.byref(info), ctypes.sizeof(info), SHGFI_SYSICONINDEX
        )
        if not result or int(info.iIcon) < 0:
            return None
        image_list = ctypes.c_void_p()
        hr = shell32.SHGetImageList(SHIL_JUMBO, ctypes.byref(_IID_IIMAGELIST), ctypes.byref(image_list))
        if hr != 0 or not image_list.value:
            return None
        try:
            vtable = ctypes.cast(
                image_list, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))
            ).contents
            get_icon_type = ctypes.WINFUNCTYPE(
                ctypes.c_long, ctypes.c_void_p, ctypes.c_int, ctypes.c_uint,
                ctypes.POINTER(wintypes.HICON),
            )
            get_icon = get_icon_type(vtable[10])
            hicon = wintypes.HICON()
            if get_icon(image_list, int(info.iIcon), ILD_TRANSPARENT, ctypes.byref(hicon)) != 0:
                return None
            if not hicon.value:
                return None
            try:
                return _hicon_to_image(hicon.value)
            finally:
                user32.DestroyIcon(hicon)
        finally:
            vtable = ctypes.cast(
                image_list, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))
            ).contents
            release_type = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
            release_type(vtable[2])(image_list)
    except Exception:
        return None


def extract_icon(path: Path) -> Image.Image | None:
    if Image is None:
        return None
    try:
        path = Path(path)
        if not path.is_file():
            return None
        # Windows shell image list gives the 256px base app icon for both
        # .exe and .lnk files, without the shortcut-arrow overlay.
        jumbo = _jumbo_icon(path)
        if jumbo is not None:
            return jumbo
        # Executables and icon files often contain a high-resolution icon.
        # SHGetFileInfo only exposes the 32px shell image, which looks soft on
        # the phone, so ask the shell for the 256px variant first.
        if path.suffix.lower() in {".exe", ".dll", ".ico"}:
            large = wintypes.HICON()
            small = wintypes.HICON()
            try:
                result = shell32.SHDefExtractIconW(
                    str(path), 0, 0, ctypes.byref(large), ctypes.byref(small),
                    256 | (256 << 16),
                )
                if result == 0 and large.value:
                    try:
                        image = _hicon_to_image(large.value)
                        if image is not None:
                            return image
                    finally:
                        user32.DestroyIcon(large)
                        if small.value:
                            user32.DestroyIcon(small)
            except Exception:
                pass
        shell_info = _SHFILEINFO()
        result = shell32.SHGetFileInfoW(
            str(path), 0, ctypes.byref(shell_info), ctypes.sizeof(shell_info),
            SHGFI_ICON | SHGFI_LARGEICON,
        )
        if not result or not shell_info.hIcon:
            return None
        try:
            return _hicon_to_image(int(shell_info.hIcon))
        finally:
            user32.DestroyIcon(shell_info.hIcon)
    except Exception:
        return None


class IconCache:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._misses: set[str] = set()

    def png_for_path(self, source: str | os.PathLike[str] | None) -> Path | None:
        if not source:
            return None
        try:
            path = Path(source).resolve()
            stat = path.stat()
            if not path.is_file():
                return None
        except OSError:
            return None
        key = hashlib.sha1(
            f"{path}|{stat.st_size}|{getattr(stat, 'st_mtime_ns', int(stat.st_mtime * 1e9))}".encode(
                "utf-8", "ignore"
            )
        ).hexdigest()
        target = self.root / f"{key}.png"
        if target.is_file():
            return target
        if key in self._misses:
            return None
        with self._lock:
            if target.is_file():
                return target
            if key in self._misses:
                return None
            image = extract_icon(path)
            if image is None:
                self._misses.add(key)
                return None
            try:
                image.save(target, "PNG")
            except OSError:
                self._misses.add(key)
                return None
        return target

    def png_for_pid(self, pid: int) -> Path | None:
        if psutil is None or not pid:
            return None
        try:
            exe = psutil.Process(int(pid)).exe()
        except Exception:
            return None
        if not exe:
            return None
        return self.png_for_path(exe)
