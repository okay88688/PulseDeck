"""Real-time output-audio spectrum (Windows WASAPI loopback) for PulseDeck.

Only 32 normalized band levels leave this module; raw audio is never stored,
logged or sent anywhere.
"""
from __future__ import annotations

import math
import threading
import time
import warnings
from typing import Callable

try:
    import numpy as np
except Exception:  # pragma: no cover - optional runtime dependency
    np = None

LogFn = Callable[[str], None]


class SpectrumAnalyzer:
    BANDS = 32

    def __init__(self, log: LogFn | None = None) -> None:
        self.log = log or (lambda _msg: None)
        self._bins = [0.0] * self.BANDS
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._available = False
        self._last_error = ""
        self._last_update = 0.0

    def start(self) -> None:
        if np is None:
            self.log("频谱分析不可用：缺少 numpy")
            return
        if self._thread:
            return
        self._thread = threading.Thread(target=self._loop, name="pulsedeck-spectrum", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    @property
    def available(self) -> bool:
        return self._available

    def latest(self) -> list[float]:
        with self._lock:
            return list(self._bins)

    def _fail(self, exc: Exception) -> None:
        text = f"{type(exc).__name__}: {exc}"
        if text != self._last_error:
            self._last_error = text
            self.log(f"频谱采集失败（将自动重试）: {text}")
        self._available = False
        with self._lock:
            self._bins = [0.0] * self.BANDS
            self._last_update = time.time()

    def _loop(self) -> None:
        try:
            # Import on the analyzer thread only.  soundcard/Media Foundation
            # may touch COM; importing it on the main thread would change the
            # apartment used later by pycaw volume control.
            import soundcard as sc
            warnings.filterwarnings("ignore", message="data discontinuity in recording")
        except Exception as exc:
            self._fail(exc)
            return
        while not self._stop.is_set():
            recorder = None
            try:
                speaker = sc.default_speaker()
                microphone = sc.get_microphone(id=str(speaker.name), include_loopback=True)
                rate = int(getattr(speaker, "samplerate", 0) or 48000)
                with microphone.recorder(samplerate=rate, channels=2, blocksize=2048) as recorder:
                    self._available = True
                    self._last_error = ""
                    self.log(f"频谱已接入系统音频回环 · {rate} Hz")
                    while not self._stop.is_set():
                        data = recorder.record(numframes=2048)
                        self._process(data, rate)
            except Exception as exc:
                if self._stop.is_set():
                    return
                self._fail(exc)
                self._stop.wait(3.0)
            finally:
                recorder = None

    def _process(self, data, rate: int) -> None:
        if np is None or data is None:
            return
        arr = np.asarray(data, dtype=np.float32)
        if arr.size == 0:
            return
        if arr.ndim > 1:
            mono = arr.mean(axis=1)
        else:
            mono = arr
        if mono.size < 128:
            return
        raw_rms = float(np.sqrt(np.mean(np.square(mono))))
        frames = int(min(mono.size, 4096))
        sample = mono[-frames:]
        windowed = sample * np.hanning(frames)
        spectrum = np.abs(np.fft.rfft(windowed))
        freqs = np.fft.rfftfreq(frames, 1.0 / rate)
        top = min(16000.0, rate * 0.45)
        edges = np.geomspace(40.0, max(80.0, top), self.BANDS + 1)
        mags: list[float] = []
        for i in range(self.BANDS):
            lo, hi = float(edges[i]), float(edges[i + 1])
            mask = (freqs >= lo) & (freqs < hi)
            if not np.any(mask):
                mags.append(0.0)
                continue
            mags.append(float(np.sqrt(np.mean(np.square(spectrum[mask])))))
        peak = max(mags) if mags else 0.0
        values: list[float] = []
        for mag in mags:
            if peak <= 1e-7:
                values.append(0.0)
                continue
            relative_db = 20.0 * math.log10((mag + 1e-9) / peak)
            level = max(0.0, min(1.0, (relative_db + 48.0) / 48.0))
            values.append(level ** 1.15)
        gate = max(0.0, min(1.0, (raw_rms - 0.0002) / 0.0020))
        with self._lock:
            previous = self._bins
            self._bins = [
                round(max(0.0, min(1.0, (v * gate) if (v * gate) >= previous[i] else previous[i] * 0.80)), 3)
                for i, v in enumerate(values)
            ]
            self._last_update = time.time()


def demo_bins(t: float, bands: int = 32) -> list[float]:
    """Smooth synthetic spectrum used only by --demo screenshots."""
    out: list[float] = []
    for i in range(bands):
        base = abs(math.sin(t * 1.8 + i * 0.57)) * abs(math.cos(t * 0.71 + i * 0.21))
        high = abs(math.sin(t * 3.2 + i * 0.33)) * 0.35
        envelope = 0.25 + 0.75 * abs(math.sin(t * 0.9 + i * 0.09))
        v = (0.12 + base * 0.72 + high) * envelope
        out.append(round(max(0.04, min(1.0, v)), 3))
    return out
