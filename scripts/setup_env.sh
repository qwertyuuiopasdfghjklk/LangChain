#!/bin/bash
# ============================================
# LangChain Test Framework - 环境初始化脚本
# (Linux / macOS)
# ============================================

set -e

echo "============================================"
echo " LangChain Test Framework - 环境初始化脚本"
echo " (Linux / macOS)"
echo "============================================"
echo ""

# 检查 Python 版本
PYTHON_CMD=""
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo "[错误] 未检测到 Python，请先安装 Python 3.11+"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "[INFO] 检测到 Python 版本: $PYTHON_VERSION"

if [ "$($PYTHON_CMD -c "import sys; print(sys.version_info >= (3, 11))")" != "True" ]; then
    echo "[错误] 需要 Python 3.11+，当前版本: $PYTHON_VERSION"
    exit 1
fi
echo "[OK] Python 版本检查通过"

# 创建虚拟环境
if [ ! -d ".venv" ]; then
    echo "[INFO] 创建虚拟环境 .venv/"
    $PYTHON_CMD -m venv .venv
    echo "[OK] 虚拟环境创建成功"
else
    echo "[OK] 虚拟环境已存在"
fi

# 激活虚拟环境
echo "[INFO] 激活虚拟环境…"
source .venv/bin/activate

# 升级 pip
echo "[INFO] 升级 pip…"
$PYTHON_CMD -m pip install --upgrade pip -q

# 安装依赖（优先使用国内镜像）
echo "[INFO] 安装项目依赖…"
echo ""
echo "方式 1: 默认安装"
echo "  pip install -r requirements.txt"
echo ""
echo "方式 2: 国内镜像加速（推荐）"
echo "  pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple"
echo ""
read -p "请选择安装方式 (1/2, 默认 2): " choice

if [ "$choice" = "1" ]; then
    pip install -r requirements.txt
else
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
fi

echo "[OK] 依赖安装成功"

# 配置 .env
if [ ! -f ".env" ]; then
    echo "[INFO] 创建 .env 配置文件（从 .env.example 复制）"
    cp .env.example .env
    echo "[INFO] 请编辑 .env 文件，填入你的 API Key"
    echo "   文件路径: $(pwd)/.env"
else
    echo "[OK] .env 配置文件已存在"
fi

echo ""
echo "============================================"
echo " 环境初始化完成！"
echo "============================================"
echo ""
echo "下一步："
echo "  1. 编辑 .env 文件配置模型参数"
echo "  2. 运行示例：python examples/run_log_analyzer.py"
echo "  3. 运行测试：pytest"
echo ""
echo "注意：每次打开新终端，请先激活虚拟环境："
echo "  source .venv/bin/activate"
echo ""
