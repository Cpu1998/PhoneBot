#!/bin/bash
# PhoneBot 一键安装脚本 (Raspberry Pi OS)
set -e

echo "========================================"
echo "  PhoneBot 安装脚本"
echo "========================================"

# 1. 系统更新
echo ""
echo "[1/5] 更新系统..."
sudo apt-get update -y

# 2. 安装系统依赖
echo ""
echo "[2/5] 安装系统依赖..."
sudo apt-get install -y \
    python3-pip \
    python3-venv \
    libopencv-dev \
    python3-opencv \
    libatlas-base-dev \
    libjasper-dev \
    libqtgui4 \
    python3-dev \
    libqt4-test \
    zerotier-one \
    -y

# 3. 创建虚拟环境
echo ""
echo "[3/5] 创建 Python 虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 4. 安装 Python 依赖
echo ""
echo "[4/5] 安装 Python 依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# 5. 配置
echo ""
echo "[5/5] 配置..."
mkdir -p snapshots

echo ""
echo "========================================"
echo "  ✅ 安装完成!"
echo "========================================"
echo ""
echo "  启动命令:"
echo "    source venv/bin/activate"
echo "    python app.py"
echo ""
echo "  ZeroTier 配置:"
echo "    sudo zerotier-cli join <你的网络ID>"
echo ""
echo "  开机自启 (可选):"
echo "    参考 doc/assembly-guide.md 中的 systemd 配置"
echo ""
