"""
FlowData Core CLI 模块
提供命令行交互功能
"""

import asyncio
import cmd
import sys
from typing import Dict, Any, List
try:
    from .utils.logger import get_logger
except ImportError:
    from utils.logger import get_logger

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
                
                if plugin.metadata.tags:
                    print(f"   标签: {', '.join(plugin.metadata.tags)}")
                
                if plugin.metadata.inputs:
                    print(f"   输入: {len(plugin.metadata.inputs)} 个")
                    for inp in plugin.metadata.inputs:
                        required = "必需" if inp.required else "可选"
                        print(f"     - {inp.name} ({inp.type}) - {required}")
                
                if plugin.metadata.outputs:
                    print(f"   输出: {len(plugin.metadata.outputs)} 个")
                    for out in plugin.metadata.outputs:
                        print(f"     - {out.name} ({out.type})")
                
                if plugin.metadata.config:
                    print(f"   配置: {len(plugin.metadata.config)} 个")
                    for cfg in plugin.metadata.config:
                        required = "必需" if cfg.required else "可选"
                        default = f"默认: {cfg.default}" if hasattr(cfg, 'default') else ""
                        print(f"     - {cfg.name} ({cfg.type}) - {required} {default}")
                
                print("-" * 80)
                
        except Exception as e:
            print(f"❌ 获取插件列表失败: {str(e)}")
            logger.error(f"CLI 获取插件列表失败: {str(e)}")
    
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
                print(f"   名称: {flow.config.name}")
                print(f"   描述: {flow.config.description}")
                print(f"   版本: {flow.config.version}")
                print(f"   状态: {flow.status}")
                print(f"   节点数量: {len(flow.nodes)}")
                
                if flow.nodes:
                    print("   节点列表:")
                    for node in flow.nodes:
                        print(f"     - {node.id}: {node.name} ({node.plugin_name})")
                
                print("-" * 80)
                
        except Exception as e:
            print(f"❌ 获取流程图列表失败: {str(e)}")
            logger.error(f"CLI 获取流程图列表失败: {str(e)}")
    
    def do_status(self, arg):
        """查看系统状态"""
        try:
            status = self.core.get_system_status()
            
            print("\n🔍 系统状态:")
            print("=" * 80)
            print(f"运行状态: {'🟢 运行中' if status['running'] else '🔴 已停止'}")
            print(f"初始化状态: {'✅ 已初始化' if status['initialized'] else '❌ 未初始化'}")
            
            # 流程图状态
            flows_info = status['flows']
            print(f"\n📊 流程图状态:")
            print(f"  总数: {flows_info['total_flows']}")
            print(f"  运行中: {flows_info['running_flows']}")
            print(f"  已完成: {flows_info['completed_flows']}")
            print(f"  失败: {flows_info['failed_flows']}")
            
            # 插件状态
            plugins_info = status['plugins']
            print(f"\n📦 插件状态:")
            print(f"  总数: {plugins_info['total_plugins']}")
            print(f"  已加载: {plugins_info['loaded_plugins']}")
            print(f"  未加载: {plugins_info['unloaded_plugins']}")
            print(f"  错误: {plugins_info['error_plugins']}")
            
            # 调度器状态
            scheduler_info = status['scheduler']
            print(f"\n⚡ 调度器状态:")
            print(f"  最大并发数: {scheduler_info['max_concurrent']}")
            print(f"  运行中任务: {scheduler_info['running_tasks']}")
            print(f"  已完成任务: {scheduler_info['completed_tasks']}")
            print(f"  失败任务: {scheduler_info['failed_tasks']}")
            print(f"  活跃执行: {scheduler_info['active_executions']}")
            
            # 运行时状态
            runtime_info = status['runtime']
            print(f"\n🐍 运行时状态:")
            print(f"  沙箱启用: {'✅ 是' if runtime_info['sandbox_enabled'] else '❌ 否'}")
            print(f"  最大工作进程: {runtime_info['max_workers']}")
            print(f"  内存限制: {runtime_info['memory_limit']}")
            print(f"  超时设置: {runtime_info['timeout']}秒")
            
            # 通信状态
            comm_info = status['communication']
            print(f"\n📡 通信状态:")
            for comm_type, comm_status in comm_info.items():
                if isinstance(comm_status, dict):
                    running = "🟢 运行中" if comm_status.get('running', False) else "🔴 已停止"
                    print(f"  {comm_type}: {running}")
                    if 'client_count' in comm_status:
                        print(f"    客户端数量: {comm_status['client_count']}")
                    if 'host' in comm_status and 'port' in comm_status:
                        print(f"    地址: {comm_status['host']}:{comm_status['port']}")
            
            print("=" * 80)
            
        except Exception as e:
            print(f"❌ 获取系统状态失败: {str(e)}")
            logger.error(f"CLI 获取系统状态失败: {str(e)}")
    
    def do_plugin(self, arg):
        """查看特定插件的详细信息"""
        if not arg:
            print("❌ 请指定插件名称，例如: plugin median_denoiser")
            return
        
        plugin_name = arg.strip()
        try:
            plugin = self.core.get_plugin(plugin_name)
            
            if not plugin:
                print(f"❌ 未找到插件: {plugin_name}")
                return
            
            print(f"\n📦 插件详情: {plugin_name}")
            print("=" * 80)
            print(f"名称: {plugin.metadata.name}")
            print(f"版本: {plugin.metadata.version}")
            print(f"类型: {plugin.metadata.type}")
            print(f"状态: {plugin.status}")
            print(f"描述: {plugin.metadata.description}")
            print(f"作者: {plugin.metadata.author}")
            print(f"分类: {plugin.metadata.category}")
            
            if plugin.metadata.tags:
                print(f"标签: {', '.join(plugin.metadata.tags)}")
            
            if plugin.metadata.inputs:
                print(f"\n输入参数 ({len(plugin.metadata.inputs)} 个):")
                for inp in plugin.metadata.inputs:
                    required = "必需" if inp.required else "可选"
                    print(f"  - {inp.name} ({inp.type}) - {required}")
                    if inp.description:
                        print(f"    描述: {inp.description}")
            
            if plugin.metadata.outputs:
                print(f"\n输出参数 ({len(plugin.metadata.outputs)} 个):")
                for out in plugin.metadata.outputs:
                    print(f"  - {out.name} ({out.type})")
                    if out.description:
                        print(f"    描述: {out.description}")
            
            if plugin.metadata.config:
                print(f"\n配置参数 ({len(plugin.metadata.config)} 个):")
                for cfg in plugin.metadata.config:
                    required = "必需" if cfg.required else "可选"
                    print(f"  - {cfg.name} ({cfg.type}) - {required}")
                    if cfg.description:
                        print(f"    描述: {cfg.description}")
                    if hasattr(cfg, 'default') and cfg.default is not None:
                        print(f"    默认值: {cfg.default}")
                    if hasattr(cfg, 'enum') and cfg.enum:
                        print(f"    可选值: {', '.join(map(str, cfg.enum))}")
            
            print("=" * 80)
            
        except Exception as e:
            print(f"❌ 获取插件详情失败: {str(e)}")
            logger.error(f"CLI 获取插件详情失败: {str(e)}")
    
    def do_flow(self, arg):
        """查看特定流程图的详细信息"""
        if not arg:
            print("❌ 请指定流程图ID，例如: flow news_processing")
            return
        
        flow_id = arg.strip()
        try:
            flow = self.core.get_flow(flow_id)
            
            if not flow:
                print(f"❌ 未找到流程图: {flow_id}")
                return
            
            print(f"\n📊 流程图详情: {flow_id}")
            print("=" * 80)
            print(f"ID: {flow.id}")
            print(f"名称: {flow.config.name}")
            print(f"描述: {flow.config.description}")
            print(f"版本: {flow.config.version}")
            print(f"状态: {flow.status}")
            
            if flow.nodes:
                print(f"\n节点列表 ({len(flow.nodes)} 个):")
                for i, node in enumerate(flow.nodes, 1):
                    print(f"\n{i}. 节点ID: {node.id}")
                    print(f"   名称: {node.name}")
                    print(f"   类型: {node.node_type}")
                    print(f"   插件: {node.plugin_name}")
                    
                    if node.config:
                        print(f"   配置:")
                        for key, value in node.config.items():
                            print(f"     {key}: {value}")
                    
                    if node.inputs:
                        print(f"   输入: {', '.join(node.inputs)}")
                    
                    if node.outputs:
                        print(f"   输出: {', '.join(node.outputs)}")
            
            print("=" * 80)
            
        except Exception as e:
            print(f"❌ 获取流程图详情失败: {str(e)}")
            logger.error(f"CLI 获取流程图详情失败: {str(e)}")
    
    def do_executions(self, arg):
        """查看执行状态"""
        try:
            # 获取调度器状态
            scheduler_info = self.core.get_scheduler_status()
            
            print("\n⚡ 执行状态:")
            print("=" * 80)
            print(f"运行中任务: {scheduler_info['running_tasks']}")
            print(f"已完成任务: {scheduler_info['completed_tasks']}")
            print(f"失败任务: {scheduler_info['failed_tasks']}")
            print(f"活跃执行: {scheduler_info['active_executions']}")
            print(f"总任务数: {scheduler_info['total_tasks']}")
            
            if scheduler_info['active_executions'] > 0:
                print(f"\n活跃执行详情:")
                # 这里可以添加获取具体执行详情的逻辑
                print("  (详细执行信息功能待实现)")
            
            print("=" * 80)
            
        except Exception as e:
            print(f"❌ 获取执行状态失败: {str(e)}")
            logger.error(f"CLI 获取执行状态失败: {str(e)}")
    
    def do_reload(self, arg):
        """重新加载插件"""
        if not arg:
            print("❌ 请指定插件名称，例如: reload median_denoiser")
            return
        
        plugin_name = arg.strip()
        try:
            if self.core.plugin_manager.load_plugin(plugin_name):
                print(f"✅ 插件 {plugin_name} 重新加载成功")
            else:
                print(f"❌ 插件 {plugin_name} 重新加载失败")
        except Exception as e:
            print(f"❌ 重新加载插件失败: {str(e)}")
            logger.error(f"CLI 重新加载插件失败: {str(e)}")
    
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
