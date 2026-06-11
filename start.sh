#!/bin/bash
DIR="$(cd "$(dirname "$0")" && pwd)"

# Clean up old instance
pkill -f funasr_web.py 2>/dev/null
sleep 2

# Clear proxy env vars that interfere with Gradio startup
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY all_proxy ALL_PROXY
export no_proxy="127.0.0.1,localhost,::1"

source "$DIR/funasr_env/bin/activate"
echo "启动中，约 30 秒后访问 http://localhost:7860 ..."
echo "终端按 Ctrl+C 退出"
echo ""
python3 -u "$DIR/funasr_web.py"
