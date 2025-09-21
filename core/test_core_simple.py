#!/usr/bin/env python3
"""
简化的 Core 测试脚本
"""

import asyncio
import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

async def test_core_plugins():
    """测试 Core 的插件发现和加载"""
    print("=== 测试 Core 插件发现和加载 ===")
    
    try:
        # 导入 Core
        from core import FlowDataCore
        
        # 创建核心系统
        core = FlowDataCore()
        print("✓ Core 系统创建成功")
        
        # 启动系统
        print("启动 Core 系统...")
        await core.start()
        print("✓ Core 系统启动成功")
        
        # 测试插件发现
        print("\n测试插件发现...")
        plugins = core.list_plugins()
        print(f"✓ 发现 {len(plugins)} 个插件")
        
        # 查找目标插件
        target_plugins = ['median_denoiser', 'data_generator']
        found_plugins = []
        
        for plugin in plugins:
            plugin_name = plugin.metadata.name
            print(f"  - {plugin_name} ({plugin.metadata.type}) - {plugin.status}")
            if plugin_name in target_plugins:
                found_plugins.append(plugin)
        
        if len(found_plugins) == len(target_plugins):
            print("✓ 所有目标插件都已发现")
        else:
            print(f"✗ 只发现 {len(found_plugins)}/{len(target_plugins)} 个目标插件")
            return False
        
        # 测试插件加载
        print("\n测试插件加载...")
        for plugin in found_plugins:
            if plugin.status != 'loaded':
                print(f"加载插件 {plugin.metadata.name}...")
                if core.plugin_manager.load_plugin(plugin.metadata.name):
                    print(f"✓ 插件 {plugin.metadata.name} 加载成功")
                else:
                    print(f"✗ 插件 {plugin.metadata.name} 加载失败")
                    return False
            else:
                print(f"✓ 插件 {plugin.metadata.name} 已加载")
        
        # 测试系统状态
        print("\n测试系统状态...")
        system_status = core.get_system_status()
        print("✓ 系统状态获取成功")
        print(f"  流程图数量: {system_status['flows']['total_flows']}")
        print(f"  插件数量: {system_status['plugins']['total_plugins']}")
        print(f"  运行时状态: {system_status['runtime']['sandbox_enabled']}")
        
        return True
        
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # 停止系统
        if 'core' in locals():
            print("\n停止 Core 系统...")
            await core.stop()
            print("✓ Core 系统已停止")

async def main():
    """主测试函数"""
    print("开始 Core 插件测试...")
    
    try:
        # 测试 Core 插件功能
        success = await test_core_plugins()
        
        if success:
            print("\n🎉 Core 插件测试通过！")
            print("Core 系统能够正确发现和加载中位数降噪插件和数据生成器插件。")
            return 0
        else:
            print("\n⚠️ Core 插件测试失败，请检查相关功能。")
            return 1
        
    except Exception as e:
        print(f"\n✗ 测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
