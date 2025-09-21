from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class RuntimeConfig(BaseModel):
    python_version: str = Field(default=">=3.8", description="Python 版本要求")
    max_workers: int = Field(default=10, description="最大工作进程数")
    memory_limit: str = Field(default="2GB", description="内存限制")
    timeout: int = Field(default=300, description="执行超时时间（秒）")
    sandbox_enabled: bool = Field(default=True, description="是否启用沙箱")

class SchedulerConfig(BaseModel):
    queue_size: int = Field(default=1000, description="任务队列大小")
    max_concurrent: int = Field(default=1, description="最大并发数")
    retry_attempts: int = Field(default=3, description="重试次数")
    retry_delay: int = Field(default=5, description="重试延迟（秒）")

class CommunicationConfig(BaseModel):
    http_port: int = Field(default=8080, description="HTTP 端口")
    websocket_port: int = Field(default=8081, description="WebSocket 端口")
    socket_port: int = Field(default=8082, description="Socket 端口")
    host: str = Field(default="0.0.0.0", description="监听地址")

class LoggingConfig(BaseModel):
    level: LogLevel = Field(default=LogLevel.INFO, description="日志级别")
    format: str = Field(default="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    file: str = Field(default="flowdata.log", description="日志文件")
    console: bool = Field(default=True, description="是否输出到控制台")

class SecurityConfig(BaseModel):
    max_execution_time: int = Field(default=300, description="最大执行时间（秒）")
    allowed_modules: List[str] = Field(default=["json", "datetime", "math", "re", "collections"])
    blocked_functions: List[str] = Field(default=["open", "exec", "eval", "compile", "input"])

class PluginConfig(BaseModel):
    local_path: str = Field(default="./plugins", description="本地插件路径")
    auto_discover: bool = Field(default=True, description="自动发现插件")
    max_instances: int = Field(default=50, description="最大插件实例数")

class CoreConfig(BaseModel):
    runtime: RuntimeConfig = Field(default_factory=RuntimeConfig)
    scheduler: SchedulerConfig = Field(default_factory=SchedulerConfig)
    communication: CommunicationConfig = Field(default_factory=CommunicationConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    plugins: PluginConfig = Field(default_factory=PluginConfig)
    
    class Config:
        extra = "allow"
