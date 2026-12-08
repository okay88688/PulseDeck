@echo off
chcp 65001 >nul
cd /d "%~dp0"
title PulseDeck 环境安装
echo.
echo  ============================================
echo    PulseDeck 电脑伴侣 - 首次环境安装
echo  ============================================
echo.

set "PULSEDECK_PY=%~dp0runtime\python.exe"
if exist "%PULSEDECK_PY%" (
  echo 检测到便携版内置 Python，无需安装依赖。
  "%PULSEDECK_PY%" -c "import sys; print('Python:', sys.version.split()[0]); print('位置:', sys.executable)"
  echo.
  echo  可以直接双击 start.bat 启动。
  echo.
  pause
  exit /b 0
)

where python >nul 2>nul
if errorlevel 1 (
  echo [错误] 没有找到 Python。请安装 Python 3.11 - 3.12，并勾选 Add to PATH。
  echo 下载地址: https://www.python.org/downloads/
  echo 或者使用自带 Python 的便携版，直接双击 start.bat。
  pause
  exit /b 1
)
set "PULSEDECK_PY=python"

echo 使用的 Python:
"%PULSEDECK_PY%" -c "import sys; print(sys.executable); print(sys.version.split()[0])"
echo.
echo 正在安装依赖（首次需要联网，约 30-60 秒）...
"%PULSEDECK_PY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :fail

echo.
echo  安装完成。以后双击 start.bat 即可启动。
echo.
pause
exit /b 0

:fail
echo.
echo [错误] 安装失败，请检查网络后重试。
pause
exit /b 1
