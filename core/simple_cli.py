"""
简化的 FlowData Core CLI 模块
提供命令行交互功能
"""

import cmd
import sys
from typing import Dict, Any, List

class SimpleLogger:
    """简单的日志记录器"""
    
    def __init__(self, name):
        self.name = name
    
    def info(self, message):
        print(f"[INFO] {message}")
    
    def error(self, message):
        print(f"[ERROR] {message}")
    
    def warning(self, message):
        print(f"[WARNING] {message}")

def get_logger(name):
    """获取日志记录器"""
    return SimpleLogger(name)

logger = get_logger(__name__)

class FlowDataCLI(cmd.Cmd):
    """FlowData Core 命令行界面"""
    
    intro = """
╔══════════════════════════════════════════════════════════════╗
║                    FlowData Core CLI                        ║
║                                                              ║
║  输入 'help' 查看可用命令                                    ║
║  输入 'quit' 或 'exit' 退出                                 ║
╚══════════════════════════════════════════════════════════════╝
"""
    prompt = "flowdata> "
    
    def __init__(self, core):
        super().__init__()
        self.core = core
        self.running = True
    
    def do_plugins(self, arg):
        """查看所有已安装的插件"""
        try:
            plugins = self.core.list_plugins()
            
            if not plugins:
                print("📦 未发现任何插件")
                return
            
            print(f"\n📦 发现 {len(plugins)} 个插件:")
            print("=" * 80)
            
            for i, plugin in enumerate(plugins, 1):
                print(f"\n{i}. 插件名称: {plugin.metadata.name}")
                print(f"   版本: {plugin.metadata.version}")
                print(f"   类型: {plugin.metadata.type}")
                print(f"   状态: {plugin.status}")
                print(f"   描述: {plugin.metadata.description}")
                print(f"   作者: {plugin.metadata.author}")
                print(f"   分类: {plugin.metadata.category}")
                
                if hasattr(plugin.metadata, 'tags') and plugin.metadata.tags:
                    print(f"   标签: {', '.join(plugin.metadata.tags)}")
                
                if hasattr(plugin.metadata, 'inputs') and plugin.metadata.inputs:
                    print(f"   输入: {len(plugin.metadata.inputs)} 个")
                    for inp in plugin.metadata.inputs:
                        required = "必需" if hasattr(inp, 'required') and inp.required else "可选"
                        print(f"     - {inp.name} ({inp.type}) - {required}")
                
                if hasattr(plugin.metadata, 'outputs') and plugin.metadata.outputs:
                    print(f"   输出: {len(plugin.metadata.outputs)} 个")
                    for out in plugin.metadata.outputs:
                        print(f"     - {out.name} ({out.type})")
                
                if hasattr(plugin.metadata, 'config') and plugin.metadata.config:
                    print(f"   配置: {len(plugin.metadata.config)} 个")
                    for cfg in plugin.metadata.config:
                        required = "必需" if hasattr(cfg, 'required') and cfg.required else "可选"
                        default = f"默认: {cfg.default}" if hasattr(cfg, 'default') and cfg.default is not None else ""
                        print(f"     - {cfg.name} ({cfg.type}) - {required} {default}")
                
                print("-" * 80)
                
        except Exception as e:
            print(f"❌ 获取插件列表失败: {str(e)}")
            logger.error(f"CLI 获取插件列表失败: {str(e)}")
    
    def do_status(self, arg):
        """查看系统状态"""
        try:
            status = self.core.get_system_status()
            
            print("\n🔍 系统状态:")
            print("=" * 80)
            print(f"运行状态: {'🟢 运行中' if status.get('running', False) else '🔴 已停止'}")
            print(f"初始化状态: {'✅ 已初始化' if status.get('initialized', False) else '❌ 未初始化'}")
            
            # 流程图状态
            flows_info = status.get('flows', {})
            print(f"\n📊 流程图状态:")
            print(f"  总数: {flows_info.get('total_flows', 0)}")
            print(f"  运行中: {flows_info.get('running_flows', 0)}")
            print(f"  已完成: {flows_info.get('completed_flows', 0)}")
            print(f"  失败: {flows_info.get('failed_flows', 0)}")
            
            # 插件状态
            plugins_info = status.get('plugins', {})
            print(f"\n📦 插件状态:")
            print(f"  总数: {plugins_info.get('total_plugins', 0)}")
            print(f"  已加载: {plugins_info.get('loaded_plugins', 0)}")
            print(f"  未加载: {plugins_info.get('unloaded_plugins', 0)}")
            print(f"  错误: {plugins_info.get('error_plugins', 0)}")
            
            # 调度器状态
            scheduler_info = status.get('scheduler', {})
            print(f"\n⚡ 调度器状态:")
            print(f"  最大并发数: {scheduler_info.get('max_concurrent', 0)}")
            print(f"  运行中任务: {scheduler_info.get('running_tasks', 0)}")
            print(f"  已完成任务: {scheduler_info.get('completed_tasks', 0)}")
            print(f"  失败任务: {scheduler_info.get('failed_tasks', 0)}")
            print(f"  活跃执行: {scheduler_info.get('active_executions', 0)}")
            
            # 运行时状态
            runtime_info = status.get('runtime', {})
            print(f"\n🐍 运行时状态:")
            print(f"  沙箱启用: {'✅ 是' if runtime_info.get('sandbox_enabled', False) else '❌ 否'}")
            print(f"  最大工作进程: {runtime_info.get('max_workers', 0)}")
            print(f"  内存限制: {runtime_info.get('memory_limit', 'N/A')}")
            print(f"  超时设置: {runtime_info.get('timeout', 0)}秒")
            
            print("=" * 80)
            
        except Exception as e:
            print(f"❌ 获取系统状态失败: {str(e)}")
            logger.error(f"CLI 获取系统状态失败: {str(e)}")
    
    def do_flows(self, arg):
        """查看所有已注册的流程图"""
        try:
            flows = self.core.list_flows()
            
            if not flows:
                print("📊 未发现任何流程图")
                return
            
            print(f"\n📊 发现 {len(flows)} 个流程图:")
            print("=" * 80)
            
            for i, flow in enumerate(flows, 1):
                print(f"\n{i}. 流程图ID: {flow.id}")
                if hasattr(flow, 'config'):
                    print(f"   名称: {flow.config.name}")
                    print(f"   描述: {flow.config.description}")
                    print(f"   版本: {flow.config.version}")
                print(f"   状态: {flow.status}")
                print(f"   节点数量: {len(flow.nodes) if hasattr(flow, 'nodes') else 0}")
                
                if hasattr(flow, 'nodes') and flow.nodes:
                    print("   节点列表:")
                    for node in flow.nodes:
                        print(f"     - {node.id}: {node.name} ({node.plugin_name})")
                
                print("-" * 80)
                
        except Exception as e:
            print(f"❌ 获取流程图列表失败: {str(e)}")
            logger.error(f"CLI 获取流程图列表失败: {str(e)}")
    
    def do_quit(self, arg):
        """退出 CLI"""
        print("\n👋 再见！")
        self.running = False
        return True
    
    def do_exit(self, arg):
        """退出 CLI"""
        return self.do_quit(arg)
    
    def do_EOF(self, arg):
        """处理 Ctrl+D"""
        return self.do_quit(arg)
    
    def default(self, line):
        """处理未知命令"""
        print(f"❓ 未知命令: {line}")
        print("输入 'help' 查看可用命令")
    
    def emptyline(self):
        """处理空行"""
        pass

class CLIManager:
    """CLI 管理器"""
    
    def __init__(self, core):
        self.core = core
        self.cli = FlowDataCLI(core)
    
    def start(self):
        """启动 CLI"""
        try:
            print("🚀 启动 FlowData Core CLI...")
            self.cli.cmdloop()
        except KeyboardInterrupt:
            print("\n\n👋 收到中断信号，退出 CLI")
        except Exception as e:
            print(f"❌ CLI 运行失败: {str(e)}")
            logger.error(f"CLI 运行失败: {str(e)}")
        finally:
            print("🔚 CLI 已退出")

# 便捷函数
def start_cli(core):
    """启动 CLI 的便捷函数"""
    cli_manager = CLIManager(core)
    cli_manager.start()
