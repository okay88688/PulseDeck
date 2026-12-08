@echo off
chcp 65001 >nul
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0pc\install_quick_connect.ps1"
echo.
echo PulseDeck USB auto-connect is enabled.
echo It will start the computer-side agent automatically after Windows login.
pause
