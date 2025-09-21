#!/usr/bin/env python3
"""
演示 FlowData Core CLI 功能的脚本
"""

import asyncio
import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def demo_cli_with_core():
    """演示 CLI 与 Core 系统的交互"""
    print("🚀 启动 FlowData Core 演示...")
    
    try:
        # 导入 Core 系统
        from core.core import FlowDataCore
        
        # 创建核心系统
        core = FlowDataCore()
        print("✅ Core 系统创建成功")
        
        # 启动系统
        print("启动 Core 系统...")
        await core.start()
        print("✅ Core 系统启动成功")
        
        # 等待一下让系统完全启动
        await asyncio.sleep(1)
        
        # 启动 CLI
        print("\n📱 启动 CLI 界面...")
        from simple_cli import start_cli
        
        # 在后台线程中启动 CLI
        import threading
        cli_thread = threading.Thread(target=start_cli, args=(core,), daemon=True)
        cli_thread.start()
        
        print("✅ CLI 已在后台启动")
        print("\n🎯 现在你可以使用以下命令:")
        print("  - 'plugins' - 查看所有已安装的插件")
        print("  - 'status' - 查看系统状态")
        print("  - 'flows' - 查看流程图")
        print("  - 'quit' 或 'exit' - 退出 CLI")
        
        # 等待 CLI 运行
        print("\n⏳ 等待 CLI 运行...")
        await asyncio.sleep(5)
        
        # 检查系统状态
        print("\n🔍 检查系统状态...")
        status = core.get_system_status()
        print(f"系统运行状态: {'🟢 运行中' if status['running'] else '🔴 已停止'}")
        print(f"插件数量: {status['plugins']['total_plugins']}")
        print(f"流程图数量: {status['flows']['total_flows']}")
        
        print("\n✅ 演示完成！")
        
    except Exception as e:
        print(f"❌ 演示失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 停止系统
        if 'core' in locals():
            try:
                print("\n🔚 正在关闭 Core 系统...")
                await core.stop()
                print("✅ Core 系统已关闭")
            except:
                pass
    
    return True

def demo_cli_standalone():
    """演示独立的 CLI 功能"""
    print("\n=== 独立 CLI 演示 ===")
    
    try:
        from simple_cli import FlowDataCLI
        
        # 创建一个模拟的 core 对象，包含一些示例数据
        class DemoCore:
            def list_plugins(self):
                # 返回模拟的插件数据
                class MockPlugin:
                    def __init__(self, name, version, type, status, description, author, category):
                        self.metadata = type('MockMetadata', (), {
                            'name': name,
                            'version': version,
                            'type': type,
                            'description': description,
                            'author': author,
                            'category': category,
                            'tags': ['demo', 'test'],
                            'inputs': [],
                            'outputs': [],
                            'config': []
                        })()
                        self.status = status
            
                plugins = []
                
                # 创建中位数降噪插件
                median_plugin = MockPlugin("median_denoiser", "1.0.0", "local_package", "loaded", 
                                         "中位数降噪插件，使用滑动窗口中位数对数据进行降噪处理", 
                                         "FlowData Team", "processor")
                # 添加输入输出配置
                median_plugin.metadata.inputs = [
                    type('MockInput', (), {'name': 'data', 'type': 'list', 'required': True, 'description': '输入数据列表'})()
                ]
                median_plugin.metadata.outputs = [
                    type('MockOutput', (), {'name': 'denoised_data', 'type': 'list', 'description': '降噪后的数据列表'})()
                ]
                median_plugin.metadata.config = [
                    type('MockConfig', (), {'name': 'window_size', 'type': 'int', 'required': False, 'default': 5, 'description': '滑动窗口大小'})()
                ]
                plugins.append(median_plugin)
                
                # 创建数据生成器插件
                generator_plugin = MockPlugin("data_generator", "1.0.0", "local_package", "loaded", 
                                           "数据生成器插件，生成测试用的带噪声数据", 
                                           "FlowData Team", "collector")
                generator_plugin.metadata.outputs = [
                    type('MockOutput', (), {'name': 'raw_data', 'type': 'list', 'description': '生成的原始数据列表'})()
                ]
                generator_plugin.metadata.config = [
                    type('MockConfig', (), {'name': 'data_type', 'type': 'string', 'required': False, 'default': 'noisy_signal', 'description': '数据类型'})()
                ]
                plugins.append(generator_plugin)
                
                # 创建新闻收集器插件
                news_plugin = MockPlugin("news_collector", "1.0.0", "local_package", "loaded", 
                                       "新闻收集器插件，从RSS源收集新闻", 
                                       "FlowData Team", "collector")
                news_plugin.metadata.outputs = [
                    type('MockOutput', (), {'name': 'news_data', 'type': 'list', 'description': '收集的新闻数据'})()
                ]
                news_plugin.metadata.config = [
                    type('MockConfig', (), {'name': 'rss_url', 'type': 'string', 'required': True, 'description': 'RSS源URL'})()
                ]
                plugins.append(news_plugin)
                
                return plugins
            
            def list_flows(self):
                # 返回模拟的流程图数据
                class MockFlow:
                    def __init__(self, id, name, description, version, status, nodes):
                        self.id = id
                        self.config = type('MockConfig', (), {
                            'name': name,
                            'description': description,
                            'version': version
                        })()
                        self.status = status
                        self.nodes = nodes
                
                return [
                    MockFlow("news_processing", "新闻处理流程", "从RSS源收集新闻，翻译为英文，并进行分析", 
                            "1.0.0", "ready", [
                                type('MockNode', (), {'id': 'collector', 'name': '新闻收集器', 'plugin_name': 'news_collector'})(),
                                type('MockNode', (), {'id': 'translator', 'name': '新闻翻译器', 'plugin_name': 'news_translator'})()
                            ]),
                    MockFlow("denoising_test", "数据降噪测试流程", "测试中位数降噪插件的功能", 
                            "1.0.0", "ready", [
                                type('MockNode', (), {'id': 'data_generator', 'name': '数据生成器', 'plugin_name': 'data_generator'})(),
                                type('MockNode', (), {'id': 'median_denoiser', 'name': '中位数降噪器', 'plugin_name': 'median_denoiser'})()
                            ])
                ]
            
            def get_system_status(self):
                return {
                    'running': True,
                    'initialized': True,
                    'flows': {
                        'total_flows': 2,
                        'running_flows': 0,
                        'completed_flows': 0,
                        'failed_flows': 0
                    },
                    'plugins': {
                        'total_plugins': 3,
                        'loaded_plugins': 3,
                        'unloaded_plugins': 0,
                        'error_plugins': 0
                    },
                    'scheduler': {
                        'max_concurrent': 1,
                        'running_tasks': 0,
                        'completed_tasks': 0,
                        'failed_tasks': 0,
                        'active_executions': 0
                    },
                    'runtime': {
                        'sandbox_enabled': True,
                        'max_workers': 10,
                        'memory_limit': '2GB',
                        'timeout': 300
                    },
                    'communication': {
                        'socket': {
                            'running': True,
                            'host': '0.0.0.0',
                            'port': 8082,
                            'client_count': 0
                        }
                    }
                }
            
            def get_scheduler_status(self):
                return {
                    'running_tasks': 0,
                    'completed_tasks': 0,
                    'failed_tasks': 0,
                    'active_executions': 0,
                    'total_tasks': 0
                }
        
        demo_core = DemoCore()
        
        print("🎭 创建演示 Core 系统...")
        print("✅ 演示 Core 系统创建成功")
        
        print("\n📱 启动 CLI 界面...")
        print("现在你可以使用以下命令来查看演示数据:")
        print("  - 'plugins' - 查看演示插件")
        print("  - 'status' - 查看演示系统状态")
        print("  - 'flows' - 查看演示流程图")
        print("  - 'quit' 或 'exit' - 退出 CLI")
        
        # 启动 CLI
        from simple_cli import start_cli
        start_cli(demo_core)
        
        return True
        
    except Exception as e:
        print(f"❌ 独立 CLI 演示失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("🎬 FlowData Core CLI 功能演示")
    print("=" * 60)
    
    try:
        # 演示独立的 CLI 功能
        standalone_success = demo_cli_standalone()
        
        if standalone_success:
            print("\n🎉 CLI 演示完成！")
            print("你现在已经体验了 FlowData Core CLI 的所有主要功能。")
            print("\n主要特性:")
            print("✅ 查看所有已安装的插件")
            print("✅ 查看系统运行状态")
            print("✅ 查看流程图信息")
            print("✅ 友好的命令行界面")
            print("✅ 完整的帮助系统")
        else:
            print("\n⚠️ CLI 演示部分失败")
            return 1
        
        return 0
        
    except Exception as e:
        print(f"\n✗ 演示过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
