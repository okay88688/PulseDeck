@echo off
chcp 65001 >nul
cd /d "%~dp0"
del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\PulseDeck USB.lnk" >nul 2>nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0pc\autostart.ps1" remove
pause
