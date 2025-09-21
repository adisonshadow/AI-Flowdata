#!/usr/bin/env python3
"""
只测试插件功能的脚本
"""

import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_plugins_directly():
    """直接测试插件功能"""
    print("=== 直接测试插件功能 ===")
    
    try:
        # 测试中位数降噪插件
        print("\n1. 测试中位数降噪插件...")
        from plugins.examples.median_denoiser.main import MedianDenoiserPlugin
        
        config = {'window_size': 5, 'padding_method': 'edge'}
        plugin = MedianDenoiserPlugin(config)
        
        # 测试数据
        test_data = [1.0, 2.0, 100.0, 3.0, 4.0, 5.0, 200.0, 6.0, 7.0, 8.0]
        print(f"   原始数据: {test_data}")
        
        result = plugin.execute({'data': test_data}, config)
        if 'error' not in result:
            print(f"   降噪后数据: {result['denoised_data']}")
            print("   ✓ 中位数降噪插件测试成功")
        else:
            print(f"   ✗ 插件执行失败: {result['error']}")
            return False
        
        # 测试数据生成器插件
        print("\n2. 测试数据生成器插件...")
        from plugins.examples.data_generator.main import DataGeneratorPlugin
        
        config = {'data_type': 'noisy_signal', 'length': 10, 'noise_level': 0.5}
        plugin = DataGeneratorPlugin(config)
        
        result = plugin.execute({}, config)
        if 'error' not in result:
            print(f"   生成的数据: {result['raw_data']}")
            print("   ✓ 数据生成器插件测试成功")
        else:
            print(f"   ✗ 插件执行失败: {result['error']}")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ 插件测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_plugin_manager():
    """测试插件管理器"""
    print("\n=== 测试插件管理器 ===")
    
    try:
        from core.plugin_manager import PluginManager
        
        # 创建插件管理器
        plugins_path = "core/plugins/examples"
        plugin_manager = PluginManager(plugins_path=plugins_path, max_instances=50)
        
        print(f"插件路径: {plugins_path}")
        print(f"插件路径存在: {os.path.exists(plugins_path)}")
        
        # 发现插件
        plugins = plugin_manager.discover_plugins()
        print(f"发现的插件数量: {len(plugins)}")
        
        for plugin in plugins:
            print(f"  - {plugin.metadata.name} ({plugin.metadata.type}) - {plugin.status}")
        
        return len(plugins) > 0
        
    except Exception as e:
        print(f"✗ 插件管理器测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("开始插件功能测试...")
    
    try:
        # 测试插件功能
        plugins_success = test_plugins_directly()
        
        # 测试插件管理器
        manager_success = test_plugin_manager()
        
        # 总结测试结果
        print("\n=== 测试结果总结 ===")
        print(f"插件功能测试: {'✓ 通过' if plugins_success else '✗ 失败'}")
        print(f"插件管理器测试: {'✓ 通过' if manager_success else '✗ 失败'}")
        
        if all([plugins_success, manager_success]):
            print("\n🎉 所有插件测试通过！")
            print("中位数降噪插件和数据生成器插件工作正常。")
            return 0
        else:
            print("\n⚠️ 部分测试失败，请检查相关功能。")
            return 1
        
    except Exception as e:
        print(f"\n✗ 测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
