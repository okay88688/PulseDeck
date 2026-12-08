# Third-party notices

PulseDeck is a personal project. It would not exist without these projects:

- **PhoneBox** — https://github.com/ersinkoc/phonebox (MIT). Product inspiration only:
  the local-agent / USB-first / no-cloud panel approach. No PhoneBox source code is included.
- **Android SDK Platform-Tools** — `pc/adb/adb.exe` and its DLLs are redistributed for convenience.
  They are part of Google's Android SDK Platform-Tools and subject to the Android SDK license terms:
  https://developer.android.com/studio/terms
- **LRCLIB** — https://lrclib.net — public lyrics API used by the PC agent.
- **Python packages** — FastAPI, Uvicorn, websockets, psutil, winsdk, pycaw, comtypes, httpx,
  python-multipart, numpy, soundcard, Pillow, and their transitive dependencies. Each package keeps
  its own license; see the package metadata in your Python environment.
- **Python runtime (portable build)** — the portable package bundles CPython 3.11 in `runtime\`
  under the Python Software Foundation license (see `runtime\LICENSE.txt`); bundled packages keep
  their licenses in the corresponding `*.dist-info` folders.
- **Windows APIs** — accessed through winsdk (media sessions), pycaw (system volume), psutil (system
  metrics), Pillow (screen capture), and ctypes (clipboard / window lock).
- The PulseDeck icon, demo cover art, demo lyrics, and UI are original to this project.
