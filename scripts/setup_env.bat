@echo off
chcp 65001 >nul
echo ============================================
echo  LangChain Test Framework - 环境初始化脚本
echo  (Windows)
echo ============================================
echo.

REM 检查 Python 版本
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.11+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

python -c "import sys; assert sys.version_info >= (3, 11), '需要 Python 3.11+'" >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] Python 版本低于 3.11，请升级
    pause
    exit /b 1
)
echo [OK] Python 版本检查通过

REM 创建虚拟环境
if not exist ".venv\" (
    echo [INFO] 创建虚拟环境 .venv\
    python -m venv .venv
    if %errorlevel% neq 0 (
        echo [错误] 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo [OK] 虚拟环境创建成功
) else (
    echo [OK] 虚拟环境已存在
)

REM 激活虚拟环境
echo [INFO] 激活虚拟环境…
call .venv\Scripts\activate.bat

REM 升级 pip
echo [INFO] 升级 pip…
python -m pip install --upgrade pip -q

REM 安装依赖
echo [INFO] 安装项目依赖…
echo.
echo 方式 1: 默认安装
echo   pip install -r requirements.txt
echo.
echo 方式 2: 国内镜像加速（推荐）
echo   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
echo.

set /p choice="请选择安装方式 (1/2, 默认 2): "
if "%choice%"=="1" (
    pip install -r requirements.txt
) else (
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
)

if %errorlevel% neq 0 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo [OK] 依赖安装成功

REM 配置 .env
if not exist ".env" (
    echo [INFO] 创建 .env 配置文件（从 .env.example 复制）
    copy .env.example .env >nul
    echo [INFO] 请编辑 .env 文件，填入你的 API Key
    echo   文件路径: %cd%\.env
) else (
    echo [OK] .env 配置文件已存在
)

echo.
echo ============================================
echo  环境初始化完成！
echo ============================================
echo.
echo 下一步：
echo   1. 编辑 .env 文件配置模型参数
echo   2. 运行示例：python examples/run_log_analyzer.py
echo   3. 运行测试：pytest
echo.
echo 注意：每次打开新终端，请先激活虚拟环境：
echo   .venv\Scripts\activate
echo.

pause
