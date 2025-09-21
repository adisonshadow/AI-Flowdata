"""
Biezhi SDK 异常定义

定义插件开发过程中可能遇到的各种异常类型。
"""


class BiezhiError(Exception):
    """Biezhi SDK 基础异常类"""
    
    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}
    
    def __str__(self):
        if self.details:
            return f"{self.message} - 详情: {self.details}"
        return self.message


class BiezhiConnectionError(BiezhiError):
    """连接相关异常"""
    
    def __init__(self, message: str, host: str = None, port: int = None, details: dict = None):
        super().__init__(message, details)
        self.host = host
        self.port = port
    
    def __str__(self):
        base_msg = super().__str__()
        if self.host and self.port:
            return f"{base_msg} (连接到 {self.host}:{self.port})"
        return base_msg


class BiezhiDataError(BiezhiError):
    """数据处理相关异常"""
    
    def __init__(self, message: str, data: dict = None, details: dict = None):
        super().__init__(message, details)
        self.data = data
    
    def __str__(self):
        base_msg = super().__str__()
        if self.data:
            return f"{base_msg} - 数据: {self.data}"
        return base_msg


class BiezhiTimeoutError(BiezhiError):
    """超时相关异常"""
    
    def __init__(self, message: str, timeout: float = None, details: dict = None):
        super().__init__(message, details)
        self.timeout = timeout
    
    def __str__(self):
        base_msg = super().__str__()
        if self.timeout:
            return f"{base_msg} - 超时时间: {self.timeout}秒"
        return base_msg


class BiezhiSerializationError(BiezhiDataError):
    """数据序列化异常"""
    pass


class BiezhiDeserializationError(BiezhiDataError):
    """数据反序列化异常"""
    pass
