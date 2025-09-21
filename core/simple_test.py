#!/usr/bin/env python3
"""
简单的插件功能测试脚本
"""

import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_median_denoiser_plugin():
    """测试中位数降噪插件"""
    print("=== 测试中位数降噪插件 ===")
    
    try:
        # 导入插件
        from plugins.examples.median_denoiser.main import MedianDenoiserPlugin
        
        # 创建插件实例
        config = {'window_size': 5, 'padding_method': 'edge'}
        plugin = MedianDenoiserPlugin(config)
        
        # 测试数据（包含异常值）
        test_data = [1.0, 2.0, 100.0, 3.0, 4.0, 5.0, 200.0, 6.0, 7.0, 8.0]
        print(f"原始数据: {test_data}")
        
        # 执行插件
        result = plugin.execute({'data': test_data}, config)
        
        if 'error' not in result:
            denoised_data = result['denoised_data']
            metadata = result['metadata']
            print(f"降噪后数据: {denoised_data}")
            print(f"元数据: {metadata}")
            print("✓ 插件功能测试成功")
            return True
        else:
            print(f"✗ 插件执行失败: {result['error']}")
            return False
            
    except Exception as e:
        print(f"✗ 插件测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_data_generator_plugin():
    """测试数据生成器插件"""
    print("\n=== 测试数据生成器插件 ===")
    
    try:
        # 导入插件
        from plugins.examples.data_generator.main import DataGeneratorPlugin
        
        # 创建插件实例
        config = {'data_type': 'noisy_signal', 'length': 10, 'noise_level': 0.5}
        plugin = DataGeneratorPlugin(config)
        
        # 执行插件
        result = plugin.execute({}, config)
        
        if 'error' not in result:
            raw_data = result['raw_data']
            metadata = result['metadata']
            print(f"生成的数据: {raw_data}")
            print(f"元数据: {metadata}")
            print("✓ 数据生成器插件测试成功")
            return True
        else:
            print(f"✗ 插件执行失败: {result['error']}")
            return False
            
    except Exception as e:
        print(f"✗ 插件测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_plugin_discovery():
    """测试插件发现功能"""
    print("\n=== 测试插件发现功能 ===")
    
    try:
        # 检查插件目录
        plugins_dir = Path("plugins/examples")
        if not plugins_dir.exists():
            print("✗ 插件目录不存在")
            return False
        
        # 列出插件
        plugins = []
        for item in plugins_dir.iterdir():
            if item.is_dir() and not item.name.startswith('.'):
                plugin_yaml = item / "plugin.yaml"
                if plugin_yaml.exists():
                    plugins.append(item.name)
        
        print(f"发现的插件: {plugins}")
        
        target_plugins = ['median_denoiser', 'data_generator', 'news_collector', 'news_translator']
        found_plugins = [p for p in plugins if p in target_plugins]
        
        print(f"目标插件: {target_plugins}")
        print(f"找到的插件: {found_plugins}")
        
        if len(found_plugins) >= 2:  # 至少找到中位数降噪和数据生成器
            print("✓ 插件发现功能正常")
            return True
        else:
            print("✗ 插件发现功能异常")
            return False
            
    except Exception as e:
        print(f"✗ 插件发现测试失败: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("开始插件功能测试...")
    
    try:
        # 测试插件发现
        discovery_success = test_plugin_discovery()
        
        # 测试中位数降噪插件
        denoiser_success = test_median_denoiser_plugin()
        
        # 测试数据生成器插件
        generator_success = test_data_generator_plugin()
        
        # 总结测试结果
        print("\n=== 测试结果总结 ===")
        print(f"插件发现测试: {'✓ 通过' if discovery_success else '✗ 失败'}")
        print(f"中位数降噪插件: {'✓ 通过' if denoiser_success else '✗ 失败'}")
        print(f"数据生成器插件: {'✓ 通过' if generator_success else '✗ 失败'}")
        
        if all([discovery_success, denoiser_success, generator_success]):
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
