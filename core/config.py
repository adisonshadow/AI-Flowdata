import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path
from .models.config import CoreConfig
from .utils.logger import get_logger

logger = get_logger(__name__)

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or "config.yaml"
        self.config: CoreConfig = CoreConfig()
        self._load_config()
    
    def _load_config(self) -> None:
        """加载配置文件"""
        try:
            # 尝试从指定路径加载
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config_data = yaml.safe_load(f)
                    if config_data and 'core' in config_data:
                        self.config = CoreConfig(**config_data['core'])
                        logger.info(f"从 {self.config_path} 加载配置成功")
                    else:
                        logger.warning(f"配置文件 {self.config_path} 格式不正确，使用默认配置")
            else:
                logger.info(f"配置文件 {self.config_path} 不存在，使用默认配置")
            
            # 从环境变量覆盖配置
            self._load_from_env()
            
        except Exception as e:
            logger.error(f"加载配置文件失败: {str(e)}，使用默认配置")
    
    def _load_from_env(self) -> None:
        """从环境变量加载配置"""
        # 运行时配置
        if os.getenv('FLOWDATA_MAX_WORKERS'):
            self.config.runtime.max_workers = int(os.getenv('FLOWDATA_MAX_WORKERS'))
        
        if os.getenv('FLOWDATA_MEMORY_LIMIT'):
            self.config.runtime.memory_limit = os.getenv('FLOWDATA_MEMORY_LIMIT')
        
        if os.getenv('FLOWDATA_TIMEOUT'):
            self.config.runtime.timeout = int(os.getenv('FLOWDATA_TIMEOUT'))
        
        if os.getenv('FLOWDATA_SANDBOX_ENABLED'):
            self.config.runtime.sandbox_enabled = os.getenv('FLOWDATA_SANDBOX_ENABLED').lower() == 'true'
        
        # 调度器配置
        if os.getenv('FLOWDATA_MAX_CONCURRENT'):
            self.config.scheduler.max_concurrent = int(os.getenv('FLOWDATA_MAX_CONCURRENT'))
        
        if os.getenv('FLOWDATA_QUEUE_SIZE'):
            self.config.scheduler.queue_size = int(os.getenv('FLOWDATA_QUEUE_SIZE'))
        
        # 通信配置
        if os.getenv('FLOWDATA_HTTP_PORT'):
            self.config.communication.http_port = int(os.getenv('FLOWDATA_HTTP_PORT'))
        
        if os.getenv('FLOWDATA_WEBSOCKET_PORT'):
            self.config.communication.websocket_port = int(os.getenv('FLOWDATA_WEBSOCKET_PORT'))
        
        if os.getenv('FLOWDATA_SOCKET_PORT'):
            self.config.communication.socket_port = int(os.getenv('FLOWDATA_SOCKET_PORT'))
        
        if os.getenv('FLOWDATA_HOST'):
            self.config.communication.host = os.getenv('FLOWDATA_HOST')
        
        # 日志配置
        if os.getenv('FLOWDATA_LOG_LEVEL'):
            from .models.config import LogLevel
            try:
                self.config.logging.level = LogLevel(os.getenv('FLOWDATA_LOG_LEVEL').upper())
            except ValueError:
                logger.warning(f"无效的日志级别: {os.getenv('FLOWDATA_LOG_LEVEL')}")
        
        if os.getenv('FLOWDATA_LOG_FILE'):
            self.config.logging.file = os.getenv('FLOWDATA_LOG_FILE')
        
        if os.getenv('FLOWDATA_LOG_CONSOLE'):
            self.config.logging.console = os.getenv('FLOWDATA_LOG_CONSOLE').lower() == 'true'
        
        # 插件配置
        if os.getenv('FLOWDATA_PLUGINS_PATH'):
            self.config.plugins.local_path = os.getenv('FLOWDATA_PLUGINS_PATH')
        
        if os.getenv('FLOWDATA_MAX_PLUGIN_INSTANCES'):
            self.config.plugins.max_instances = int(os.getenv('FLOWDATA_MAX_PLUGIN_INSTANCES'))
        
        logger.info("环境变量配置加载完成")
    
    def get_config(self) -> CoreConfig:
        """获取配置"""
        return self.config
    
    def update_config(self, updates: Dict[str, Any]) -> None:
        """更新配置"""
        try:
            # 递归更新配置
            self._update_nested_config(self.config.dict(), updates)
            self.config = CoreConfig(**self.config.dict())
            logger.info("配置更新成功")
        except Exception as e:
            logger.error(f"配置更新失败: {str(e)}")
    
    def _update_nested_config(self, base_config: Dict[str, Any], updates: Dict[str, Any]) -> None:
        """递归更新嵌套配置"""
        for key, value in updates.items():
            if key in base_config and isinstance(base_config[key], dict) and isinstance(value, dict):
                self._update_nested_config(base_config[key], value)
            else:
                base_config[key] = value
    
    def save_config(self, path: Optional[str] = None) -> None:
        """保存配置到文件"""
        try:
            save_path = path or self.config_path
            config_data = {"core": self.config.dict()}
            
            with open(save_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, default_flow_style=False, allow_unicode=True)
            
            logger.info(f"配置已保存到 {save_path}")
        except Exception as e:
            logger.error(f"保存配置失败: {str(e)}")
    
    def reload_config(self) -> None:
        """重新加载配置"""
        logger.info("重新加载配置")
        self._load_config()
    
    def get_runtime_config(self):
        """获取运行时配置"""
        return self.config.runtime
    
    def get_scheduler_config(self):
        """获取调度器配置"""
        return self.config.scheduler
    
    def get_communication_config(self):
        """获取通信配置"""
        return self.config.communication
    
    def get_logging_config(self):
        """获取日志配置"""
        return self.config.logging
    
    def get_security_config(self):
        """获取安全配置"""
        return self.config.security
    
    def get_plugin_config(self):
        """获取插件配置"""
        return self.config.plugins
    
    def validate_config(self) -> bool:
        """验证配置有效性"""
        try:
            # 检查端口冲突
            ports = [
                self.config.communication.http_port,
                self.config.communication.websocket_port,
                self.config.communication.socket_port
            ]
            
            if len(set(ports)) != len(ports):
                logger.error("端口配置冲突")
                return False
            
            # 检查路径有效性
            if not os.path.exists(self.config.plugins.local_path):
                logger.warning(f"插件路径不存在: {self.config.plugins.local_path}")
            
            # 检查数值范围
            if self.config.runtime.max_workers <= 0:
                logger.error("最大工作进程数必须大于0")
                return False
            
            if self.config.scheduler.max_concurrent <= 0:
                logger.error("最大并发数必须大于0")
                return False
            
            logger.info("配置验证通过")
            return True
            
        except Exception as e:
            logger.error(f"配置验证失败: {str(e)}")
            return False
