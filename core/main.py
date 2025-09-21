#!/usr/bin/env python3
"""
FlowData Core 主入口文件
"""

import asyncio
import signal
import sys
import argparse
from pathlib import Path
from .core import FlowDataCore
from .utils.logger import get_logger

logger = get_logger(__name__)

class FlowDataServer:
    """FlowData 服务器"""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path
        self.core = None
        self.shutdown_event = asyncio.Event()
        
        # 设置信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """信号处理器"""
        logger.info(f"收到信号 {signum}，准备关闭...")
        self.shutdown_event.set()
    
    async def start(self):
        """启动服务器"""
        try:
            logger.info("正在启动 FlowData Core 服务器...")
            
            # 创建核心系统
            self.core = FlowDataCore(self.config_path)
            
            # 启动核心系统
            await self.core.start()
            
            logger.info("FlowData Core 服务器启动成功")
            logger.info("按 Ctrl+C 停止服务器")
            
            # 等待关闭信号
            await self.shutdown_event.wait()
            
        except Exception as e:
            logger.error(f"启动服务器失败: {str(e)}")
            raise
        finally:
            await self.stop()
    
    async def stop(self):
        """停止服务器"""
        if self.core:
            try:
                logger.info("正在停止 FlowData Core 服务器...")
                await self.core.stop()
                logger.info("FlowData Core 服务器已停止")
            except Exception as e:
                logger.error(f"停止服务器失败: {str(e)}")

async def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="FlowData Core 服务器")
    parser.add_argument(
        "--config", "-c",
        type=str,
        help="配置文件路径"
    )
    parser.add_argument(
        "--version", "-v",
        action="version",
        version="FlowData Core 0.1.0"
    )
    
    args = parser.parse_args()
    
    # 创建服务器
    server = FlowDataServer(args.config)
    
    try:
        # 启动服务器
        await server.start()
    except KeyboardInterrupt:
        logger.info("收到键盘中断信号")
    except Exception as e:
        logger.error(f"服务器运行失败: {str(e)}")
        sys.exit(1)

def run():
    """运行入口"""
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("程序被用户中断")
    except Exception as e:
        logger.error(f"程序运行失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    run()
