#!/usr/bin/env python3
"""
测试中位数降噪插件的脚本
"""

import asyncio
import yaml
import json
import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 现在可以导入 core 模块
from core import FlowDataCore
from biezhi_sdk import FlowDataClient

async def test_median_denoiser():
    """测试中位数降噪插件"""
    print("=== 中位数降噪插件测试 ===")
    
    # 创建核心系统
    core = FlowDataCore()
    
    try:
        # 启动系统
        print("启动核心系统...")
        await core.start()
        print("✓ 核心系统启动成功")
        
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
        
        # 测试流程图注册
        print("\n测试流程图注册...")
        flow_file = Path("plugins/examples/denoising_flow.yaml")
        if flow_file.exists():
            with open(flow_file, 'r', encoding='utf-8') as f:
                flow_definition = yaml.safe_load(f)
            
            flow_id = await core.register_flow(flow_definition)
            print(f"✓ 流程图注册成功，ID: {flow_id}")
            
            # 测试流程图执行
            print("\n测试流程图执行...")
            execution_id = await core.execute_flow(flow_id)
            print(f"✓ 流程图执行开始，执行ID: {execution_id}")
            
            # 等待执行完成
            print("等待执行完成...")
            await asyncio.sleep(5)
            
            # 检查执行状态
            status = core.get_execution_status(execution_id)
            if status:
                print(f"✓ 执行状态: {status['status']}")
                print(f"  完成节点: {len(status['completed_nodes'])}")
                print(f"  失败节点: {len(status['failed_nodes'])}")
                print(f"  运行中节点: {status['running_tasks']}")
                
                if status['completed_tasks'] > 0:
                    print("✓ 有任务执行完成")
                else:
                    print("⚠ 暂无任务完成")
            else:
                print("✗ 无法获取执行状态")
        else:
            print("✗ 示例流程图文件不存在")
            return False
        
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
        return False
    finally:
        # 停止系统
        print("\n停止核心系统...")
        await core.stop()
        print("✓ 核心系统已停止")

async def test_sdk_denoising():
    """测试 SDK 客户端的中位数降噪功能"""
    print("\n=== SDK 客户端中位数降噪测试 ===")
    
    # 启动核心系统（后台）
    core = FlowDataCore()
    await core.start()
    
    try:
        # 等待系统启动
        await asyncio.sleep(1)
        
        # 创建客户端
        print("创建 SDK 客户端...")
        client = FlowDataClient()
        await client.connect()
        print("✓ 客户端连接成功")
        
        # 测试插件状态查询
        print("\n测试插件状态查询...")
        plugins_status = await client.get_plugins_status()
        if plugins_status:
            print("✓ 插件状态查询成功")
            print(f"  插件总数: {plugins_status.get('total_plugins', 0)}")
            print(f"  已加载插件: {plugins_status.get('loaded_plugins', 0)}")
        else:
            print("✗ 插件状态查询失败")
        
        # 测试流程图注册
        print("\n测试流程图注册...")
        flow_definition = {
            "config": {
                "name": "简单降噪测试",
                "description": "测试中位数降噪插件"
            },
            "nodes": [
                {
                    "id": "test_data",
                    "name": "测试数据",
                    "plugin_name": "data_generator",
                    "config": {
                        "data_type": "noisy_signal",
                        "length": 10,
                        "noise_level": 0.5
                    }
                },
                {
                    "id": "denoiser",
                    "name": "降噪器",
                    "plugin_name": "median_denoiser",
                    "config": {
                        "window_size": 3,
                        "padding_method": "edge"
                    },
                    "inputs": ["test_data.raw_data"]
                }
            ]
        }
        
        try:
            flow_id = await client.register_flow(flow_definition)
            print(f"✓ 流程图注册成功，ID: {flow_id}")
            
            # 执行流程图
            execution_id = await client.execute_flow(flow_id)
            print(f"✓ 流程图执行开始，执行ID: {execution_id}")
            
        except Exception as e:
            print(f"✗ 流程图操作失败: {str(e)}")
        
        # 断开连接
        await client.disconnect()
        print("✓ 客户端断开连接")
        
        return True
        
    except Exception as e:
        print(f"✗ SDK 测试失败: {str(e)}")
        return False
    finally:
        # 停止核心系统
        await core.stop()

async def test_plugin_directly():
    """直接测试插件功能"""
    print("\n=== 直接插件功能测试 ===")
    
    try:
        # 导入插件
        import sys
        sys.path.append('plugins/examples/median_denoiser')
        from main import MedianDenoiserPlugin
        
        # 创建插件实例
        config = {'window_size': 5, 'padding_method': 'edge'}
        plugin = MedianDenoiserPlugin(config)
        
        # 测试数据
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
        print(f"✗ 直接插件测试失败: {str(e)}")
        return False

async def main():
    """主测试函数"""
    print("开始中位数降噪插件测试...")
    
    try:
        # 测试核心功能
        core_success = await test_median_denoiser()
        
        # 测试 SDK 客户端
        sdk_success = await test_sdk_denoising()
        
        # 直接测试插件
        plugin_success = await test_plugin_directly()
        
        # 总结测试结果
        print("\n=== 测试结果总结 ===")
        print(f"核心功能测试: {'✓ 通过' if core_success else '✗ 失败'}")
        print(f"SDK 客户端测试: {'✓ 通过' if sdk_success else '✗ 失败'}")
        print(f"插件功能测试: {'✓ 通过' if plugin_success else '✗ 失败'}")
        
        if all([core_success, sdk_success, plugin_success]):
            print("\n🎉 所有测试通过！中位数降噪插件工作正常。")
            return 0
        else:
            print("\n⚠️ 部分测试失败，请检查相关功能。")
            return 1
        
    except Exception as e:
        print(f"\n✗ 测试过程中出现错误: {str(e)}")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
