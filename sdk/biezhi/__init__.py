"""
Biezhi SDK - 插件开发接口

一个专为 FlowData Core（Biezhi 项目）设计的 Python SDK，
旨在帮助开发者创建与核心系统交互的插件。

版本: 0.1.0
"""

from .core import send_data, receive_data, log_message, debug, info, warning, error
from .exceptions import (
    BiezhiError,
    BiezhiConnectionError,
    BiezhiDataError,
    BiezhiTimeoutError
)

__version__ = "0.1.0"
__author__ = "FlowData Team"
__all__ = [
    "send_data",
    "receive_data", 
    "log_message",
    "debug",
    "info", 
    "warning",
    "error",
    "BiezhiError",
    "BiezhiConnectionError",
    "BiezhiDataError",
    "BiezhiTimeoutError"
]
