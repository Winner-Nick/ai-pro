@echo off
echo.
echo ===================================
echo   AI Pro Chat Web - 启动脚本
echo ===================================
echo.

REM 检查是否在正确的目录
if not exist "app.py" (
    echo 错误: 请在 chat-web 目录下运行此脚本
    echo 当前目录: %CD%
    pause
    exit /b 1
)

REM 检查Python是否可用
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python，请确保已安装 Python 3.8+
    pause
    exit /b 1
)

REM 检查.env文件
if not exist "..\..\env" (
    echo 警告: 未找到 .env 文件
    echo 请在项目根目录创建 .env 文件并配置 OpenRouter API 密钥
    echo 参考: env.example
    echo.
)

REM 检查Flask是否已安装
python -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo 正在安装 Flask...
    pip install flask>=2.3.0
    if errorlevel 1 (
        echo 错误: Flask 安装失败
        pause
        exit /b 1
    )
)

echo 启动 AI Pro Chat Web...
echo 访问地址: http://localhost:5000
echo 按 Ctrl+C 停止服务
echo.

REM 启动应用
python app.py

pause
