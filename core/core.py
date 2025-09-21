import asyncio
from typing import Dict, Any, Optional, List
from .config import ConfigManager
from .flow_manager import FlowManager
from .plugin_manager import PluginManager
from .scheduler import Scheduler
from .runtime import RuntimeManager
from .communication import CommunicationManager
from .utils.logger import setup_logging, get_logger

logger = get_logger(__name__)

class FlowDataCore:
    """FlowData 核心系统"""
    
    def __init__(self, config_path: Optional[str] = None):
        # 初始化配置管理器
        self.config_manager = ConfigManager(config_path)
        self.config = self.config_manager.get_config()
        
        # 设置日志
        setup_logging(self.config.logging)
        
        # 初始化组件
        self.flow_manager = FlowManager()
        self.plugin_manager = PluginManager(
            plugins_path=self.config.plugins.local_path,
            max_instances=self.config.plugins.max_instances
        )
        self.scheduler = Scheduler(
            max_concurrent=self.config.scheduler.max_concurrent,
            queue_size=self.config.scheduler.queue_size
        )
        self.runtime_manager = RuntimeManager(
            self.config.runtime,
            self.config.security
        )
        
        # 初始化通信管理器
        comm_config = {
            'socket': {
                'host': self.config.communication.host,
                'port': self.config.communication.socket_port
            }
        }
        self.communication_manager = CommunicationManager(comm_config)
        
        # 系统状态
        self.running = False
        self.initialized = False
        
        logger.info("FlowData Core 初始化完成")
    
    async def start(self) -> None:
        """启动核心系统"""
        if self.running:
            logger.warning("系统已在运行中")
            return
        
        try:
            logger.info("正在启动 FlowData Core...")
            
            # 验证配置
            if not self.config_manager.validate_config():
                raise ValueError("配置验证失败")
            
            # 发现插件
            logger.info("正在发现插件...")
            discovered_plugins = self.plugin_manager.discover_plugins()
            logger.info(f"发现 {len(discovered_plugins)} 个插件")
            
            # 启动通信服务
            logger.info("正在启动通信服务...")
            await self.communication_manager.start_all()
            
            # 注册消息处理器
            self._register_message_handlers()
            
            # 标记系统已启动
            self.running = True
            self.initialized = True
            
            logger.info("FlowData Core 启动成功")
            
            # 启动 CLI（如果启用）
            if hasattr(self.config, 'cli_enabled') and self.config.cli_enabled:
                asyncio.create_task(self._start_cli())
                
        except Exception as e:
            logger.error(f"启动 FlowData Core 失败: {str(e)}")
            raise
    
    async def _start_cli(self):
        """启动 CLI"""
        try:
            from .cli import start_cli
            # 在后台线程中启动 CLI
            import threading
            cli_thread = threading.Thread(target=start_cli, args=(self,), daemon=True)
            cli_thread.start()
            logger.info("CLI 已在后台启动")
        except Exception as e:
            logger.error(f"启动 CLI 失败: {str(e)}")
    
    async def stop(self) -> None:
        """停止核心系统"""
        if not self.running:
            logger.warning("系统未在运行")
            return
        
        try:
            logger.info("正在停止 FlowData Core...")
            
            # 停止通信服务
            await self.communication_manager.stop_all()
            
            # 关闭运行时
            self.runtime_manager.shutdown()
            
            # 标记系统已停止
            self.running = False
            
            logger.info("FlowData Core 已停止")
            
        except Exception as e:
            logger.error(f"停止 FlowData Core 失败: {str(e)}")
            raise
    
    def _register_message_handlers(self) -> None:
        """注册消息处理器"""
        # 注册流程图注册处理器
        self.communication_manager.register_handler(
            'socket', 'register_flow',
            self._handle_register_flow
        )
        
        # 注册流程图执行处理器
        self.communication_manager.register_handler(
            'socket', 'execute_flow',
            self._handle_execute_flow
        )
        
        # 注册状态查询处理器
        self.communication_manager.register_handler(
            'socket', 'get_status',
            self._handle_get_status
        )
        
        logger.info("消息处理器注册完成")
    
    async def _handle_register_flow(self, message: Dict[str, Any], client: Any) -> Dict[str, Any]:
        """处理流程图注册消息"""
        try:
            flow_definition = message.get('flow_definition', {})
            flow_id = self.flow_manager.register_flow(flow_definition)
            
            return {
                'type': 'register_flow_response',
                'success': True,
                'flow_id': flow_id
            }
            
        except Exception as e:
            logger.error(f"处理流程图注册消息失败: {str(e)}")
            return {
                'type': 'register_flow_response',
                'success': False,
                'error': str(e)
            }
    
    async def _handle_execute_flow(self, message: Dict[str, Any], client: Any) -> Dict[str, Any]:
        """处理流程图执行消息"""
        try:
            flow_id = message.get('flow_id')
            inputs = message.get('inputs', {})
            
            if not flow_id:
                raise ValueError("缺少流程图ID")
            
            # 获取流程图
            flow = self.flow_manager.get_flow(flow_id)
            if not flow:
                raise ValueError(f"流程图 {flow_id} 不存在")
            
            # 开始执行
            execution_id = self.flow_manager.start_flow_execution(flow_id, inputs)
            
            # 调度执行
            await self.scheduler.schedule_flow(flow, inputs)
            
            # 启动执行
            asyncio.create_task(
                self.scheduler.start_execution(execution_id, self._execute_plugin)
            )
            
            return {
                'type': 'execute_flow_response',
                'success': True,
                'execution_id': execution_id
            }
            
        except Exception as e:
            logger.error(f"处理流程图执行消息失败: {str(e)}")
            return {
                'type': 'execute_flow_response',
                'success': False,
                'error': str(e)
            }
    
    async def _handle_get_status(self, message: Dict[str, Any], client: Any) -> Dict[str, Any]:
        """处理状态查询消息"""
        try:
            status_type = message.get('type', 'system')
            
            if status_type == 'system':
                status = self.get_system_status()
            elif status_type == 'flows':
                status = self.get_flows_status()
            elif status_type == 'plugins':
                status = self.get_plugins_status()
            else:
                status = {'error': f'未知的状态类型: {status_type}'}
            
            return {
                'type': 'status_response',
                'status_type': status_type,
                'data': status
            }
            
        except Exception as e:
            logger.error(f"处理状态查询消息失败: {str(e)}")
            return {
                'type': 'status_response',
                'status_type': 'error',
                'data': {'error': str(e)}
            }
    
    async def _execute_plugin(self, plugin_name: str, inputs: Dict[str, Any], 
                             config: Dict[str, Any], task_id: str) -> Dict[str, Any]:
        """执行插件"""
        try:
            # 检查插件是否存在
            plugin = self.plugin_manager.get_plugin(plugin_name)
            if not plugin:
                raise ValueError(f"插件 {plugin_name} 不存在")
            
            # 检查插件状态
            if plugin.status != 'loaded':
                # 尝试加载插件
                if not self.plugin_manager.load_plugin(plugin_name):
                    raise ValueError(f"插件 {plugin_name} 加载失败")
            
            # 执行插件
            result = await self.runtime_manager.execute_plugin(
                plugin_name, inputs, config, task_id
            )
            
            return result
            
        except Exception as e:
            logger.error(f"执行插件 {plugin_name} 失败: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'task_id': task_id
            }
    
    async def register_flow(self, flow_definition: Dict[str, Any]) -> str:
        """注册流程图"""
        return self.flow_manager.register_flow(flow_definition)
    
    async def execute_flow(self, flow_id: str, inputs: Dict[str, Any] = None) -> str:
        """执行流程图"""
        # 获取流程图
        flow = self.flow_manager.get_flow(flow_id)
        if not flow:
            raise ValueError(f"流程图 {flow_id} 不存在")
        
        # 开始执行
        execution_id = self.flow_manager.start_flow_execution(flow_id, inputs)
        
        # 调度执行
        await self.scheduler.schedule_flow(flow, inputs)
        
        # 启动执行
        asyncio.create_task(
            self.scheduler.start_execution(execution_id, self._execute_plugin)
        )
        
        return execution_id
    
    def get_flow(self, flow_id: str) -> Optional[Any]:
        """获取流程图"""
        return self.flow_manager.get_flow(flow_id)
    
    def list_flows(self) -> List[Any]:
        """列出所有流程图"""
        return self.flow_manager.list_flows()
    
    def get_plugin(self, plugin_name: str) -> Optional[Any]:
        """获取插件"""
        return self.plugin_manager.get_plugin(plugin_name)
    
    def list_plugins(self) -> List[Any]:
        """列出所有插件"""
        return self.plugin_manager.list_plugins()
    
    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """获取执行状态"""
        return self.scheduler.get_execution_status(execution_id)
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            'running': self.running,
            'initialized': self.initialized,
            'flows': self.flow_manager.get_flow_info(),
            'plugins': self.plugin_manager.get_plugin_info(),
            'scheduler': self.scheduler.get_scheduler_info(),
            'runtime': self.runtime_manager.get_runtime_info(),
            'communication': self.communication_manager.get_status()
        }
    
    def get_flows_status(self) -> Dict[str, Any]:
        """获取流程图状态"""
        return self.flow_manager.get_flow_info()
    
    def get_plugins_status(self) -> Dict[str, Any]:
        """获取插件状态"""
        return self.plugin_manager.get_plugin_info()
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """获取调度器状态"""
        return self.scheduler.get_scheduler_info()
    
    def get_runtime_status(self) -> Dict[str, Any]:
        """获取运行时状态"""
        return self.runtime_manager.get_runtime_info()
    
    def get_communication_status(self) -> Dict[str, Any]:
        """获取通信状态"""
        return self.runtime_manager.get_runtime_info()
