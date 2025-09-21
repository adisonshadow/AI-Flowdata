"""
Biezhi SDK 核心实现

提供插件与 FlowData Core 通信的核心功能。
"""

import asyncio
import json
import logging
import os
from datetime import datetime
from typing import Dict, Any, Optional, Union
from .exceptions import (
    BiezhiConnectionError,
    BiezhiDataError,
    BiezhiTimeoutError,
    BiezhiSerializationError,
    BiezhiDeserializationError
)


class SocketClient:
    """TCP Socket 客户端，用于插件与核心系统的通信"""
    
    def __init__(self, host: str = None, port: int = None, timeout: float = 30.0):
        self.host = host or os.getenv("FLOWDATA_CORE_HOST", "localhost")
        self.port = port or int(os.getenv("FLOWDATA_PLUGIN_PORT", "12345"))
        self.timeout = timeout
        self.reader: Optional[asyncio.StreamReader] = None
        self.writer: Optional[asyncio.StreamWriter] = None
        self._connected = False
        self._retry_count = 0
        self._max_retries = 3
        
    async def connect(self) -> None:
        """建立到核心系统的连接"""
        try:
            self.reader, self.writer = await asyncio.wait_for(
                asyncio.open_connection(self.host, self.port),
                timeout=self.timeout
            )
            self._connected = True
            self._retry_count = 0
            logging.debug(f"成功连接到 {self.host}:{self.port}")
        except asyncio.TimeoutError:
            raise BiezhiTimeoutError(
                f"连接超时 ({self.timeout}秒)",
                timeout=self.timeout,
                details={"host": self.host, "port": self.port}
            )
        except ConnectionRefusedError:
            raise BiezhiConnectionError(
                f"连接被拒绝",
                host=self.host,
                port=self.port,
                details={"error": "ConnectionRefusedError"}
            )
        except Exception as e:
            raise BiezhiConnectionError(
                f"连接失败: {str(e)}",
                host=self.host,
                port=self.port,
                details={"error": str(e)}
            )
    
    async def disconnect(self) -> None:
        """断开连接"""
        if self.writer:
            self.writer.close()
            await self.writer.wait_closed()
            self._connected = False
            self.reader = None
            self.writer = None
            logging.debug("连接已断开")
    
    async def send(self, data: Dict[str, Any]) -> None:
        """发送数据到核心系统"""
        if not self._connected:
            await self.connect()
        
        try:
            # 序列化数据
            message = self._serialize_data(data)
            self.writer.write(message.encode('utf-8') + b'\n')
            await self.writer.drain()
            logging.debug(f"数据发送成功: {data}")
        except Exception as e:
            self._connected = False
            raise BiezhiDataError(
                f"数据发送失败: {str(e)}",
                data=data,
                details={"error": str(e)}
            )
    
    async def receive(self) -> Dict[str, Any]:
        """从核心系统接收数据"""
        if not self._connected:
            await self.connect()
        
        try:
            # 接收数据
            data = await asyncio.wait_for(
                self.reader.readline(),
                timeout=self.timeout
            )
            
            if not data:
                raise BiezhiDataError("接收到空数据")
            
            # 反序列化数据
            message = data.decode('utf-8').strip()
            return self._deserialize_data(message)
            
        except asyncio.TimeoutError:
            raise BiezhiTimeoutError(
                f"接收数据超时 ({self.timeout}秒)",
                timeout=self.timeout
            )
        except Exception as e:
            self._connected = False
            raise BiezhiDataError(
                f"数据接收失败: {str(e)}",
                details={"error": str(e)}
            )
    
    def _serialize_data(self, data: Dict[str, Any]) -> str:
        """序列化数据为 JSON 字符串"""
        try:
            return json.dumps(data, ensure_ascii=False)
        except (TypeError, ValueError) as e:
            raise BiezhiSerializationError(
                f"数据序列化失败: {str(e)}",
                data=data,
                details={"error": str(e)}
            )
    
    def _deserialize_data(self, message: str) -> Dict[str, Any]:
        """反序列化 JSON 字符串为字典"""
        try:
            return json.loads(message)
        except json.JSONDecodeError as e:
            raise BiezhiDeserializationError(
                f"数据反序列化失败: {str(e)}",
                data={"raw_message": message},
                details={"error": str(e)}
            )
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.disconnect()


# 全局 SocketClient 实例
_client: Optional[SocketClient] = None


def _get_client() -> SocketClient:
    """获取全局客户端实例"""
    global _client
    if _client is None:
        _client = SocketClient()
    return _client


async def send_data(data: Dict[str, Any]) -> None:
    """
    发送数据到核心系统或其他插件
    
    Args:
        data: 要发送的数据字典
        
    Raises:
        BiezhiDataError: 数据发送失败
        BiezhiConnectionError: 连接失败
        BiezhiTimeoutError: 超时
    """
    client = _get_client()
    
    # 构建消息格式
    message = {
        "type": "data",
        "timestamp": datetime.now().isoformat(),
        "data": data
    }
    
    await client.send(message)


async def receive_data() -> Dict[str, Any]:
    """
    从核心系统接收输入数据
    
    Returns:
        接收到的数据字典
        
    Raises:
        BiezhiDataError: 数据接收失败
        BiezhiConnectionError: 连接失败
        BiezhiTimeoutError: 超时
    """
    client = _get_client()
    message = await client.receive()
    
    # 提取数据部分
    if message.get("type") == "data":
        return message.get("data", {})
    else:
        return message


async def log_message(level: str, message: str, **kwargs) -> None:
    """
    记录日志消息
    
    Args:
        level: 日志级别 (debug, info, warning, error)
        message: 日志消息
        **kwargs: 额外的日志数据
    """
    # 构建日志消息
    log_data = {
        "type": "log",
        "timestamp": datetime.now().isoformat(),
        "level": level.lower(),
        "message": message,
        "data": kwargs
    }
    
    # 同时发送到核心系统和本地日志
    try:
        client = _get_client()
        await client.send(log_data)
    except Exception as e:
        # 如果发送失败，至少记录到本地
        logging.error(f"无法发送日志到核心系统: {e}")
    
    # 记录到本地日志系统
    log_level = getattr(logging, level.upper(), logging.INFO)
    if kwargs:
        logging.log(log_level, f"{message} - {kwargs}")
    else:
        logging.log(log_level, message)


# 便捷的日志函数
async def debug(message: str, **kwargs) -> None:
    """记录调试日志"""
    await log_message("debug", message, **kwargs)


async def info(message: str, **kwargs) -> None:
    """记录信息日志"""
    await log_message("info", message, **kwargs)


async def warning(message: str, **kwargs) -> None:
    """记录警告日志"""
    await log_message("warning", message, **kwargs)


async def error(message: str, **kwargs) -> None:
    """记录错误日志"""
    await log_message("error", message, **kwargs)


async def close_connection() -> None:
    """关闭与核心系统的连接"""
    global _client
    if _client:
        await _client.disconnect()
        _client = None
