#!/usr/bin/env python3
"""
测试 CLI 功能的脚本
"""

import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_cli_import():
    """测试 CLI 模块导入"""
    print("=== 测试 CLI 模块导入 ===")
    
    try:
        # 测试 CLI 模块
        from cli import FlowDataCLI, CLIManager, start_cli
        print("✅ CLI 模块导入成功")
        
        # 测试 CLI 类
        print("✅ FlowDataCLI 类可用")
        print("✅ CLIManager 类可用")
        print("✅ start_cli 函数可用")
        
        return True
        
    except Exception as e:
        print(f"❌ CLI 模块导入失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_cli_help():
    """测试 CLI 帮助功能"""
    print("\n=== 测试 CLI 帮助功能 ===")
    
    try:
        from cli import FlowDataCLI
        
        # 创建一个模拟的 core 对象
        class MockCore:
            def list_plugins(self):
                return []
            
            def list_flows(self):
                return []
            
            def get_system_status(self):
                return {
                    'running': True,
                    'initialized': True,
                    'flows': {'total_flows': 0},
                    'plugins': {'total_plugins': 0},
                    'scheduler': {'running_tasks': 0},
                    'runtime': {'sandbox_enabled': True},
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
        
        mock_core = MockCore()
        cli = FlowDataCLI(mock_core)
        
        print("✅ CLI 对象创建成功")
        print(f"提示符: {cli.prompt}")
        print(f"介绍信息长度: {len(cli.intro)}")
        
        # 测试帮助命令
        print("\n可用命令:")
        commands = [method[3:] for method in dir(cli) if method.startswith('do_')]
        for cmd in sorted(commands):
            if cmd not in ['quit', 'exit', 'EOF']:
                print(f"  - {cmd}")
        
        return True
        
    except Exception as e:
        print(f"❌ CLI 帮助功能测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_cli_commands():
    """测试 CLI 命令功能"""
    print("\n=== 测试 CLI 命令功能 ===")
    
    try:
        from cli import FlowDataCLI
        
        # 创建一个模拟的 core 对象
        class MockCore:
            def list_plugins(self):
                return []
            
            def list_flows(self):
                return []
            
            def get_system_status(self):
                return {
                    'running': True,
                    'initialized': True,
                    'flows': {'total_flows': 0},
                    'plugins': {'total_plugins': 0},
                    'scheduler': {'running_tasks': 0},
                    'runtime': {'sandbox_enabled': True},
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
        
        mock_core = MockCore()
        cli = FlowDataCLI(mock_core)
        
        # 测试 plugins 命令
        print("测试 'plugins' 命令...")
        cli.do_plugins("")
        print("✅ plugins 命令执行成功")
        
        # 测试 status 命令
        print("测试 'status' 命令...")
        cli.do_status("")
        print("✅ status 命令执行成功")
        
        # 测试 flows 命令
        print("测试 'flows' 命令...")
        cli.do_flows("")
        print("✅ flows 命令执行成功")
        
        # 测试 executions 命令
        print("测试 'executions' 命令...")
        cli.do_executions("")
        print("✅ executions 命令执行成功")
        
        return True
        
    except Exception as e:
        print(f"❌ CLI 命令功能测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("开始 CLI 功能测试...")
    
    try:
        # 测试 CLI 模块导入
        import_success = test_cli_import()
        
        # 测试 CLI 帮助功能
        help_success = test_cli_help()
        
        # 测试 CLI 命令功能
        commands_success = test_cli_commands()
        
        # 总结测试结果
        print("\n=== 测试结果总结 ===")
        print(f"CLI 模块导入: {'✓ 通过' if import_success else '✗ 失败'}")
        print(f"CLI 帮助功能: {'✓ 通过' if help_success else '✗ 失败'}")
        print(f"CLI 命令功能: {'✓ 通过' if commands_success else '✗ 失败'}")
        
        if all([import_success, help_success, commands_success]):
            print("\n🎉 所有 CLI 测试通过！")
            print("CLI 功能正常工作，可以用于查看插件、流程图和系统状态。")
            return 0
        else:
            print("\n⚠️ 部分 CLI 测试失败，请检查相关功能。")
            return 1
        
    except Exception as e:
        print(f"\n✗ 测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
