@echo off
setlocal
title ADB Toolkit Web Pro - 一键启动器

echo ======================================================
echo     ADB Toolkit Web Pro 自动化启动工具
echo ======================================================
echo.

:: 检查 Python 是否安装
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未在系统中检测到 Python 环境！
    echo 请前往 https://www.python.org/ 下载并安装。
    echo 安装时请务必勾选 "Add Python to PATH"。
    echo.
    pause
    exit /b
)

:: 运行启动脚本
python "%~dp0launcher.py"

if %errorlevel% neq 0 (
    echo.
    echo [提示] 程序异常退出。
    pause
)

endlocal
