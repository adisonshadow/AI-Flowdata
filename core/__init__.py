"""
FlowData Core - 核心调度和计算中心

FlowData Core 是 FlowData 平台的核心调度和计算引擎，负责管理有向无环图（DAG）流程图、
插件实例、数据流调度、计算执行以及 AI 模型调用。
"""

__version__ = "0.1.0"
__author__ = "FlowData Team"
__description__ = "FlowData Core - 核心调度和计算中心"

from .core import FlowDataCore
from .config import ConfigManager
from .flow_manager import FlowManager
from .plugin_manager import PluginManager
from .scheduler import Scheduler
from .runtime import RuntimeManager
from .communication import CommunicationManager

__all__ = [
    "FlowDataCore",
    "ConfigManager", 
    "FlowManager",
    "PluginManager",
    "Scheduler",
    "RuntimeManager",
    "CommunicationManager"
]
