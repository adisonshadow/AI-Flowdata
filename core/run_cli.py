#!/usr/bin/env python3
"""
运行 FlowData Core CLI 的简单脚本
"""

import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """主函数"""
    try:
        from simple_cli import FlowDataCLI
        
        # 创建一个简单的模拟 core 对象
        class SimpleCore:
            def list_plugins(self):
                # 返回简单的插件数据
                class SimplePlugin:
                    def __init__(self, name, version, type, status, description):
                        self.metadata = type('SimpleMetadata', (), {
                            'name': name,
                            'version': version,
                            'type': type,
                            'description': description,
                            'author': 'FlowData Team',
                            'category': 'demo',
                            'tags': [],
                            'inputs': [],
                            'outputs': [],
                            'config': []
                        })()
                        self.status = status
                
                return [
                    SimplePlugin("median_denoiser", "1.0.0", "local_package", "loaded", 
                               "中位数降噪插件，使用滑动窗口中位数对数据进行降噪处理"),
                    SimplePlugin("data_generator", "1.0.0", "local_package", "loaded", 
                               "数据生成器插件，生成测试用的带噪声数据"),
                    SimplePlugin("news_collector", "1.0.0", "local_package", "loaded", 
                               "新闻收集器插件，从RSS源收集新闻")
                ]
            
            def list_flows(self):
                return []
            
            def get_system_status(self):
                return {
                    'running': True,
                    'initialized': True,
                    'flows': {'total_flows': 0, 'running_flows': 0, 'completed_flows': 0, 'failed_flows': 0},
                    'plugins': {'total_plugins': 3, 'loaded_plugins': 3, 'unloaded_plugins': 0, 'error_plugins': 0},
                    'scheduler': {'running_tasks': 0, 'completed_tasks': 0, 'failed_tasks': 0, 'active_executions': 0},
                    'runtime': {'sandbox_enabled': True, 'max_workers': 10, 'memory_limit': '2GB', 'timeout': 300},
                    'communication': {}
                }
            
            def get_scheduler_status(self):
                return {
                    'running_tasks': 0,
                    'completed_tasks': 0,
                    'failed_tasks': 0,
                    'active_executions': 0,
                    'total_tasks': 0
                }
        
        # 创建核心系统
        core = SimpleCore()
        
        print("🚀 启动 FlowData Core CLI...")
        print("📱 现在可以使用以下命令:")
        print("  - 'plugins' - 查看所有已安装的插件")
        print("  - 'status' - 查看系统状态")
        print("  - 'flows' - 查看流程图")
        print("  - 'quit' 或 'exit' - 退出 CLI")
        print()
        
        # 启动 CLI
        cli = FlowDataCLI(core)
        cli.cmdloop()
        
    except KeyboardInterrupt:
        print("\n\n👋 收到中断信号，退出 CLI")
    except Exception as e:
        print(f"❌ 启动失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
