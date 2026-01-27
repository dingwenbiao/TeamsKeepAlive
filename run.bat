@echo off
REM Teams Keep-Alive 启动脚本
REM 这个脚本会检查 Python 和依赖，然后启动应用

echo ======================================
echo     Teams Keep-Alive 启动器
echo ======================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] Python 未安装或未添加到 PATH
    echo.
    echo 请从以下链接下载并安装 Python:
    echo https://www.python.org/downloads/
    echo.
    echo 安装时请勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo [成功] 检测到 Python
python --version
echo.

REM 安装依赖
echo [进行中] 安装依赖库...
python -m pip install pyautogui --quiet
if %errorlevel% neq 0 (
    echo [错误] 安装依赖失败
    pause
    exit /b 1
)
echo [成功] 依赖安装完成
echo.

REM 启动应用
echo [进行中] 启动 Teams Keep-Alive...
echo.
python teams_keep_alive.py

pause
