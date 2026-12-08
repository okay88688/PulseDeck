@echo off
chcp 65001 >nul
cd /d "%~dp0"
title PulseDeck 安装到手机
set "PULSEDECK_PY=%~dp0runtime\python.exe"
if exist "%PULSEDECK_PY%" goto :have_python
where python >nul 2>nul
if errorlevel 1 (
  echo [错误] 没有找到 Python，无法调用 adb 安装。请使用便携版，或先安装 Python。
  pause
  exit /b 1
)
set "PULSEDECK_PY=python"
:have_python
"%PULSEDECK_PY%" pc\device_tool.py install
echo.
pause
