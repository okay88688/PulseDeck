@echo off
chcp 65001 >nul
cd /d "%~dp0"
title PulseDeck 电脑伴侣
set "PULSEDECK_PY=%~dp0runtime\python.exe"
if exist "%PULSEDECK_PY%" goto :have_python
where python >nul 2>nul
if errorlevel 1 (
  echo [错误] 没有找到 Python。请先运行 setup.bat，或使用自带 Python 的便携版。
  pause
  exit /b 1
)
set "PULSEDECK_PY=python"
:have_python
"%PULSEDECK_PY%" -c "import fastapi, uvicorn, psutil, winsdk, pycaw, httpx, multipart" >nul 2>nul
if errorlevel 1 (
  echo [提示] 运行依赖不完整，先执行 setup.bat 安装。
  pause
  exit /b 1
)
"%PULSEDECK_PY%" pc\server.py
if errorlevel 1 (
  echo.
  echo 服务异常退出。请把上面的错误信息截图反馈。
  pause
)
