#!/usr/bin/env python3
"""
测试简化 CLI 功能的脚本
"""

import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_simple_cli():
    """测试简化 CLI 功能"""
    print("=== 测试简化 CLI 功能 ===")
    
    try:
        # 导入简化 CLI
        from simple_cli import FlowDataCLI, CLIManager, start_cli
        print("✅ 简化 CLI 模块导入成功")
        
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
                    'runtime': {'sandbox_enabled': True}
                }
        
        mock_core = MockCore()
        
        # 测试 CLI 对象创建
        cli = FlowDataCLI(mock_core)
        print("✅ CLI 对象创建成功")
        print(f"提示符: {cli.prompt}")
        print(f"介绍信息长度: {len(cli.intro)}")
        
        # 测试可用命令
        print("\n可用命令:")
        commands = [method[3:] for method in dir(cli) if method.startswith('do_')]
        for cmd in sorted(commands):
            if cmd not in ['quit', 'exit', 'EOF']:
                print(f"  - {cmd}")
        
        # 测试命令执行
        print("\n测试命令执行:")
        
        print("测试 'plugins' 命令...")
        cli.do_plugins("")
        print("✅ plugins 命令执行成功")
        
        print("测试 'status' 命令...")
        cli.do_status("")
        print("✅ status 命令执行成功")
        
        print("测试 'flows' 命令...")
        cli.do_flows("")
        print("✅ flows 命令执行成功")
        
        # 测试 CLI 管理器
        cli_manager = CLIManager(mock_core)
        print("✅ CLI 管理器创建成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 简化 CLI 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_cli_help():
    """测试 CLI 帮助功能"""
    print("\n=== 测试 CLI 帮助功能 ===")
    
    try:
        from simple_cli import FlowDataCLI
        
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
                    'runtime': {'sandbox_enabled': True}
                }
        
        mock_core = MockCore()
        cli = FlowDataCLI(mock_core)
        
        # 测试帮助命令
        print("测试 'help' 命令...")
        cli.do_help("")
        print("✅ help 命令执行成功")
        
        # 测试特定命令的帮助
        print("测试 'help plugins' 命令...")
        cli.do_help("plugins")
        print("✅ help plugins 命令执行成功")
        
        return True
        
    except Exception as e:
        print(f"❌ CLI 帮助功能测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("开始简化 CLI 功能测试...")
    
    try:
        # 测试简化 CLI 功能
        cli_success = test_simple_cli()
        
        # 测试 CLI 帮助功能
        help_success = test_cli_help()
        
        # 总结测试结果
        print("\n=== 测试结果总结 ===")
        print(f"简化 CLI 功能: {'✓ 通过' if cli_success else '✗ 失败'}")
        print(f"CLI 帮助功能: {'✓ 通过' if help_success else '✗ 失败'}")
        
        if all([cli_success, help_success]):
            print("\n🎉 所有简化 CLI 测试通过！")
            print("简化 CLI 功能正常工作，可以用于查看插件、流程图和系统状态。")
            print("\n使用方法:")
            print("1. 启动 Core 系统")
            print("2. 运行 'python simple_cli.py' 启动 CLI")
            print("3. 使用 'plugins' 命令查看所有已安装的插件")
            print("4. 使用 'status' 命令查看系统状态")
            print("5. 使用 'flows' 命令查看流程图")
            print("6. 使用 'quit' 或 'exit' 退出 CLI")
            return 0
        else:
            print("\n⚠️ 部分简化 CLI 测试失败，请检查相关功能。")
            return 1
        
    except Exception as e:
        print(f"\n✗ 测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
