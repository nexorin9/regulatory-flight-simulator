#!/bin/bash
# Regulatory Flight Simulator - Linux/Mac 启动脚本
# 模拟卫健委飞行检查官，生成检查问题，帮医院主动发现监管风险

# 加载环境变量
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# 运行 Python 启动脚本
python3 start.py || python start.py
