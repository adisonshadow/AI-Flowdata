from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from enum import Enum
import uuid

class PluginType(str, Enum):
    LOCAL_PACKAGE = "local_package"
    LOCAL_STANDALONE = "local_standalone"
    REMOTE = "remote"
    REPO = "repo"

class PluginStatus(str, Enum):
    DISCOVERED = "discovered"
    LOADED = "loaded"
    RUNNING = "running"
    ERROR = "error"
    DISABLED = "disabled"

class PluginInput(BaseModel):
    name: str = Field(description="输入名称")
    type: str = Field(description="数据类型")
    description: Optional[str] = Field(default=None, description="输入描述")
    required: bool = Field(default=True, description="是否必需")
    default: Optional[Any] = Field(default=None, description="默认值")

class PluginOutput(BaseModel):
    name: str = Field(description="输出名称")
    type: str = Field(description="数据类型")
    description: Optional[str] = Field(default=None, description="输出描述")

class PluginConfig(BaseModel):
    name: str = Field(description="配置名称")
    type: str = Field(description="配置类型")
    description: Optional[str] = Field(default=None, description="配置描述")
    required: bool = Field(default=False, description="是否必需")
    default: Optional[Any] = Field(default=None, description="默认值")
    enum: Optional[List[Any]] = Field(default=None, description="枚举值列表")

class PluginMetadata(BaseModel):
    name: str = Field(description="插件名称")
    version: str = Field(description="插件版本")
    description: Optional[str] = Field(default=None, description="插件描述")
    author: Optional[str] = Field(default=None, description="作者")
    type: PluginType = Field(description="插件类型")
    category: Optional[str] = Field(default=None, description="插件分类")
    tags: List[str] = Field(default_factory=list, description="标签")
    inputs: List[PluginInput] = Field(default_factory=list, description="输入定义")
    outputs: List[PluginOutput] = Field(default_factory=list, description="输出定义")
    config: List[PluginConfig] = Field(default_factory=list, description="配置定义")
    dependencies: List[str] = Field(default_factory=list, description="依赖列表")
    requirements: Optional[str] = Field(default=None, description="requirements.txt 路径")
    entry_point: Optional[str] = Field(default=None, description="入口点")
    icon: Optional[str] = Field(default=None, description="图标路径")
    documentation: Optional[str] = Field(default=None, description="文档路径")
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("插件名称不能为空")
        return v.strip()

class Plugin(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="插件唯一标识")
    metadata: PluginMetadata = Field(description="插件元数据")
    status: PluginStatus = Field(default=PluginStatus.DISCOVERED, description="插件状态")
    path: str = Field(description="插件路径")
    loaded_at: Optional[str] = Field(default=None, description="加载时间")
    last_used: Optional[str] = Field(default=None, description="最后使用时间")
    usage_count: int = Field(default=0, description="使用次数")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    instance_count: int = Field(default=0, description="当前实例数")
    max_instances: int = Field(default=10, description="最大实例数")
    
    def can_create_instance(self) -> bool:
        """检查是否可以创建新实例"""
        return self.status == PluginStatus.LOADED and self.instance_count < self.max_instances
    
    def increment_instance(self):
        """增加实例计数"""
        self.instance_count += 1
        self.usage_count += 1
    
    def decrement_instance(self):
        """减少实例计数"""
        if self.instance_count > 0:
            self.instance_count -= 1
    
    def get_config_value(self, config_name: str, default: Any = None) -> Any:
        """获取配置值"""
        for config in self.metadata.config:
            if config.name == config_name:
                return config.default if config.default is not None else default
        return default
    
    def validate_inputs(self, inputs: Dict[str, Any]) -> bool:
        """验证输入数据"""
        for input_def in self.metadata.inputs:
            if input_def.required and input_def.name not in inputs:
                return False
        return True
    
    def get_required_inputs(self) -> List[str]:
        """获取必需的输入列表"""
        return [input_def.name for input_def in self.metadata.inputs if input_def.required]
    
    def get_optional_inputs(self) -> List[str]:
        """获取可选的输入列表"""
        return [input_def.name for input_def in self.metadata.inputs if not input_def.required]
