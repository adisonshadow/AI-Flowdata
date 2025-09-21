#!/usr/bin/env python3
"""
FlowData Core 测试脚本
"""

import asyncio
import yaml
import json
from pathlib import Path
from core import FlowDataCore
from biezhi_sdk import FlowDataClient

async def test_core():
    """测试核心功能"""
    print("=== FlowData Core 测试 ===")
    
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
        for plugin in plugins:
            print(f"  - {plugin.metadata.name} ({plugin.metadata.type})")
        
        # 测试流程图注册
        print("\n测试流程图注册...")
        flow_file = Path("plugins/examples/news_processing_flow.yaml")
        if flow_file.exists():
            with open(flow_file, 'r', encoding='utf-8') as f:
                flow_definition = yaml.safe_load(f)
            
            flow_id = await core.register_flow(flow_definition)
            print(f"✓ 流程图注册成功，ID: {flow_id}")
            
            # 测试流程图执行
            print("\n测试流程图执行...")
            execution_id = await core.execute_flow(flow_id)
            print(f"✓ 流程图执行开始，执行ID: {execution_id}")
            
            # 等待一段时间让执行完成
            await asyncio.sleep(2)
            
            # 检查执行状态
            status = core.get_execution_status(execution_id)
            if status:
                print(f"✓ 执行状态: {status['status']}")
                print(f"  完成节点: {len(status['completed_nodes'])}")
                print(f"  失败节点: {len(status['failed_nodes'])}")
            else:
                print("✗ 无法获取执行状态")
        else:
            print("✗ 示例流程图文件不存在")
        
        # 测试系统状态
        print("\n测试系统状态...")
        system_status = core.get_system_status()
        print("✓ 系统状态获取成功")
        print(f"  流程图数量: {system_status['flows']['total_flows']}")
        print(f"  插件数量: {system_status['plugins']['total_plugins']}")
        print(f"  运行时状态: {system_status['runtime']['sandbox_enabled']}")
        
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
        raise
    finally:
        # 停止系统
        print("\n停止核心系统...")
        await core.stop()
        print("✓ 核心系统已停止")

async def test_sdk():
    """测试 SDK 客户端"""
    print("\n=== SDK 客户端测试 ===")
    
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
        
        # 测试状态查询
        print("\n测试状态查询...")
        system_status = await client.get_system_status()
        if system_status:
            print("✓ 系统状态查询成功")
            print(f"  系统运行状态: {system_status.get('running', False)}")
        else:
            print("✗ 系统状态查询失败")
        
        # 测试插件状态查询
        print("\n测试插件状态查询...")
        plugins_status = await client.get_plugins_status()
        if plugins_status:
            print("✓ 插件状态查询成功")
            print(f"  插件总数: {plugins_status.get('total_plugins', 0)}")
        else:
            print("✗ 插件状态查询失败")
        
        # 测试流程图注册
        print("\n测试流程图注册...")
        flow_definition = {
            "config": {
                "name": "测试流程图",
                "description": "用于测试的简单流程图"
            },
            "nodes": [
                {
                    "id": "test_node",
                    "name": "测试节点",
                    "plugin_name": "news_collector",
                    "config": {"rss_urls": ["https://test.com/rss"]}
                }
            ]
        }
        
        try:
            flow_id = await client.register_flow(flow_definition)
            print(f"✓ 流程图注册成功，ID: {flow_id}")
        except Exception as e:
            print(f"✗ 流程图注册失败: {str(e)}")
        
        # 断开连接
        await client.disconnect()
        print("✓ 客户端断开连接")
        
    except Exception as e:
        print(f"✗ SDK 测试失败: {str(e)}")
        raise
    finally:
        # 停止核心系统
        await core.stop()

async def main():
    """主测试函数"""
    try:
        # 测试核心功能
        await test_core()
        
        # 测试 SDK 客户端
        await test_sdk()
        
        print("\n=== 所有测试完成 ===")
        
    except Exception as e:
        print(f"\n✗ 测试过程中出现错误: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
