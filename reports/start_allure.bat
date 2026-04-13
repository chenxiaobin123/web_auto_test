@echo off
chcp 65001 >nul
echo ============================================
echo     Allure 测试报告查看器
echo ============================================
echo.
echo 正在启动本地服务器...
echo 报告将在 http://localhost:8000 打开
echo.
echo 按 Ctrl+C 可以停止服务器
echo ============================================
echo.

cd /d "%~dp0"

REM 检查是否有Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到Python，请先安装Python
    echo.
    pause
    exit /b 1
)

echo [信息] 使用Python启动HTTP服务器...
echo.

REM 启动Python HTTP服务器
python -m http.server 8000

pause
