#!/usr/bin/env python3
"""
启动 FlowData Core CLI 的脚本
"""

import asyncio
import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def main():
    """主函数"""
    try:
        # 导入 Core
        from core.core import FlowDataCore
        
        print("🚀 启动 FlowData Core...")
        
        # 创建核心系统
        core = FlowDataCore()
        
        # 启动系统
        await core.start()
        
        print("✅ FlowData Core 启动成功！")
        print("📱 现在可以开始使用 CLI 了...")
        
        # 启动 CLI
        from core.cli import start_cli
        start_cli(core)
        
    except KeyboardInterrupt:
        print("\n\n👋 收到中断信号，正在关闭...")
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        # 确保系统被正确关闭
        if 'core' in locals():
            try:
                await core.stop()
                print("🔚 FlowData Core 已关闭")
            except:
                pass
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
