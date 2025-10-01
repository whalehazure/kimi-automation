#!/bin/bash
# Kimi 自动化程序启动脚本（使用 Xvfb 虚拟显示）

# 设置虚拟显示
export DISPLAY=:99

# 检查 Xvfb 是否已运行
if ! pgrep -x "Xvfb" > /dev/null; then
    echo "启动 Xvfb 虚拟显示..."
    Xvfb :99 -screen 0 1920x1080x24 &
    sleep 2
fi

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# 运行程序
echo "启动 Kimi 自动化程序..."
python3 kimi_automation.py

# 清理
echo "程序已退出"

