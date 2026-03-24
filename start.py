#!/usr/bin/env python3
"""
Regulatory Flight Simulator - 启动脚本 (Python)
模拟卫健委飞行检查官，生成检查问题，帮医院主动发现监管风险
"""

import asyncio
import os
import sys
from pathlib import Path

# 添加 src 目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from dotenv import load_dotenv

from cli import run_cli


def main():
    """主函数"""
    # 加载环境变量
    load_dotenv()

    # 运行 CLI
    run_cli()


if __name__ == "__main__":
    main()
