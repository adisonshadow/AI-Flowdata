import logging
import logging.handlers
import os
from datetime import datetime
from typing import Optional, Dict, Any
from ..models.config import LoggingConfig, LogLevel

def setup_logging(
    config: LoggingConfig,
    log_dir: str = "logs"
) -> None:
    """设置日志系统"""
    
    # 创建日志目录
    os.makedirs(log_dir, exist_ok=True)
    
    # 设置根日志级别
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, config.level.value))
    
    # 清除现有的处理器
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # 创建格式化器
    formatter = logging.Formatter(config.format)
    
    # 控制台处理器
    if config.console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, config.level.value))
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
    
    # 文件处理器
    if config.file:
        file_path = os.path.join(log_dir, config.file)
        file_handler = logging.handlers.RotatingFileHandler(
            file_path,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, config.level.value))
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    # 设置第三方库的日志级别
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("fastapi").setLevel(logging.WARNING)
    logging.getLogger("websockets").setLevel(logging.WARNING)

def get_logger(name: str) -> logging.Logger:
    """获取指定名称的日志器"""
    return logging.getLogger(name)

def log_execution_start(flow_id: str, node_id: str, logger: logging.Logger) -> None:
    """记录执行开始"""
    logger.info(f"开始执行流程图 {flow_id} 节点 {node_id}")

def log_execution_success(flow_id: str, node_id: str, logger: logging.Logger, duration: float) -> None:
    """记录执行成功"""
    logger.info(f"流程图 {flow_id} 节点 {node_id} 执行成功，耗时 {duration:.2f} 秒")

def log_execution_error(flow_id: str, node_id: str, logger: logging.Logger, error: Exception, duration: float) -> None:
    """记录执行错误"""
    logger.error(f"流程图 {flow_id} 节点 {node_id} 执行失败，耗时 {duration:.2f} 秒，错误: {str(error)}")

def log_plugin_loaded(plugin_name: str, logger: logging.Logger) -> None:
    """记录插件加载"""
    logger.info(f"插件 {plugin_name} 加载成功")

def log_plugin_error(plugin_name: str, logger: logging.Logger, error: Exception) -> None:
    """记录插件错误"""
    logger.error(f"插件 {plugin_name} 加载失败: {str(error)}")

def log_flow_registered(flow_id: str, flow_name: str, logger: logging.Logger) -> None:
    """记录流程图注册"""
    logger.info(f"流程图 {flow_name} (ID: {flow_id}) 注册成功")

def log_flow_execution_start(flow_id: str, flow_name: str, logger: logging.Logger) -> None:
    """记录流程图执行开始"""
    logger.info(f"开始执行流程图 {flow_name} (ID: {flow_id})")

def log_flow_execution_complete(flow_id: str, flow_name: str, logger: logging.Logger, duration: float) -> None:
    """记录流程图执行完成"""
    logger.info(f"流程图 {flow_name} (ID: {flow_id}) 执行完成，总耗时 {duration:.2f} 秒")

def log_flow_execution_failed(flow_id: str, flow_name: str, logger: logging.Logger, error: Exception, duration: float) -> None:
    """记录流程图执行失败"""
    logger.error(f"流程图 {flow_name} (ID: {flow_id}) 执行失败，耗时 {duration:.2f} 秒，错误: {str(error)}")

class ExecutionLogger:
    """执行日志记录器"""
    
    def __init__(self, flow_id: str, node_id: str, logger: logging.Logger):
        self.flow_id = flow_id
        self.node_id = node_id
        self.logger = logger
        self.start_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        log_execution_start(self.flow_id, self.node_id, self.logger)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time:
            duration = (datetime.now() - self.start_time).total_seconds()
            
            if exc_type is None:
                log_execution_success(self.flow_id, self.node_id, self.logger, duration)
            else:
                log_execution_error(self.flow_id, self.node_id, self.logger, exc_val, duration)
