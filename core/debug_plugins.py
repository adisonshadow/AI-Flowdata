#!/usr/bin/env python3
"""
调试插件发现的脚本
"""

import sys
import os
from pathlib import Path

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def debug_plugin_discovery():
    """调试插件发现"""
    print("=== 调试插件发现 ===")
    
    # 当前工作目录
    cwd = os.getcwd()
    print(f"当前工作目录: {cwd}")
    
    # 检查各种可能的插件路径
    possible_paths = [
        "./plugins",
        "core/plugins", 
        "plugins",
        "../plugins",
        "core/plugins/examples"
    ]
    
    for path in possible_paths:
        full_path = os.path.abspath(path)
        exists = os.path.exists(full_path)
        print(f"路径: {path} -> {full_path} -> {'存在' if exists else '不存在'}")
        
        if exists:
            # 列出目录内容
            try:
                items = os.listdir(full_path)
                print(f"  内容: {items}")
                
                # 检查是否有插件目录
                plugin_dirs = []
                for item in items:
                    item_path = os.path.join(full_path, item)
                    if os.path.isdir(item_path):
                        plugin_yaml = os.path.join(item_path, "plugin.yaml")
                        if os.path.exists(plugin_yaml):
                            plugin_dirs.append(item)
                
                if plugin_dirs:
                    print(f"  发现插件目录: {plugin_dirs}")
                else:
                    print("  未发现插件目录")
                    
            except Exception as e:
                print(f"  读取目录失败: {e}")
    
    # 检查 core 目录下的插件
    core_plugins = "core/plugins"
    if os.path.exists(core_plugins):
        print(f"\n检查 {core_plugins} 目录:")
        try:
            items = os.listdir(core_plugins)
            print(f"  内容: {items}")
            
            # 检查 examples 目录
            examples_path = os.path.join(core_plugins, "examples")
            if os.path.exists(examples_path):
                examples_items = os.listdir(examples_path)
                print(f"  examples 内容: {examples_items}")
                
                # 检查每个插件
                for item in examples_items:
                    item_path = os.path.join(examples_path, item)
                    if os.path.isdir(item_path):
                        plugin_yaml = os.path.join(item_path, "plugin.yaml")
                        if os.path.exists(plugin_yaml):
                            print(f"    ✓ {item}: 有 plugin.yaml")
                        else:
                            print(f"    ✗ {item}: 无 plugin.yaml")
                            
        except Exception as e:
            print(f"  读取目录失败: {e}")

if __name__ == "__main__":
    debug_plugin_discovery()
