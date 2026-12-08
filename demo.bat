@echo off
chcp 65001 >nul
cd /d "%~dp0"
title PulseDeck 演示模式
set "PULSEDECK_PY=%~dp0runtime\python.exe"
if exist "%PULSEDECK_PY%" goto :have_python
where python >nul 2>nul
if errorlevel 1 (
  echo [错误] 没有找到 Python。请使用便携版，或先安装 Python。
  pause
  exit /b 1
)
set "PULSEDECK_PY=python"
:have_python
echo 正在启动演示模式（不读取真实媒体，不执行系统操作）…
"%PULSEDECK_PY%" pc\server.py --demo --no-adb --preview
if errorlevel 1 pause
