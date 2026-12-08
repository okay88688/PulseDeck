@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0pc\create_desktop_shortcut.ps1"
echo.
echo Desktop shortcut created: PulseDeck 传输助手
pause
