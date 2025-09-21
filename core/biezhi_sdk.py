"""
FlowData Core Python SDK 客户端
"""

import json
import socket
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime

class SocketClient:
    """Socket 客户端"""
    
    def __init__(self, host: str = "localhost", port: int = 8082):
        self.host = host
        self.port = port
        self.socket = None
        self.connected = False
        
    async def connect(self) -> bool:
        """连接到服务器"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self.connected = True
            return True
        except Exception as e:
            print(f"连接失败: {str(e)}")
            return False
    
    async def disconnect(self) -> None:
        """断开连接"""
        if self.socket:
            self.socket.close()
            self.socket = None
        self.connected = False
    
    async def send(self, message: Dict[str, Any]) -> bool:
        """发送消息"""
        if not self.connected:
            return False
        
        try:
            data = json.dumps(message).encode('utf-8')
            self.socket.send(data)
            return True
        except Exception as e:
            print(f"发送消息失败: {str(e)}")
            return False
    
    async def receive(self) -> Optional[Dict[str, Any]]:
        """接收消息"""
        if not self.connected:
            return None
        
        try:
            data = self.socket.recv(1024)
            if data:
                return json.loads(data.decode('utf-8'))
            return None
        except Exception as e:
            print(f"接收消息失败: {str(e)}")
            return None
    
    async def request(self, message: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """发送请求并等待响应"""
        if await self.send(message):
            return await self.receive()
        return None

class FlowDataClient:
    """FlowData 客户端"""
    
    def __init__(self, host: str = "localhost", port: int = 8082):
        self.client = SocketClient(host, port)
        self.connected = False
    
    async def connect(self) -> bool:
        """连接到 FlowData Core"""
        self.connected = await self.client.connect()
        return self.connected
    
    async def disconnect(self) -> None:
        """断开连接"""
        await self.client.disconnect()
        self.connected = False
    
    async def register_flow(self, flow_definition: Dict[str, Any]) -> Optional[str]:
        """注册流程图"""
        if not self.connected:
            raise ConnectionError("未连接到服务器")
        
        message = {
            'type': 'register_flow',
            'flow_definition': flow_definition
        }
        
        response = await self.client.request(message)
        if response and response.get('success'):
            return response.get('flow_id')
        else:
            error = response.get('error', '未知错误') if response else '无响应'
            raise Exception(f"注册流程图失败: {error}")
    
    async def execute_flow(self, flow_id: str, inputs: Dict[str, Any] = None) -> Optional[str]:
        """执行流程图"""
        if not self.connected:
            raise ConnectionError("未连接到服务器")
        
        message = {
            'type': 'execute_flow',
            'flow_id': flow_id,
            'inputs': inputs or {}
        }
        
        response = await self.client.request(message)
        if response and response.get('success'):
            return response.get('execution_id')
        else:
            error = response.get('error', '未知错误') if response else '无响应'
            raise Exception(f"执行流程图失败: {error}")
    
    async def get_status(self, status_type: str = "system") -> Optional[Dict[str, Any]]:
        """获取状态信息"""
        if not self.connected:
            raise ConnectionError("未连接到服务器")
        
        message = {
            'type': 'get_status',
            'status_type': status_type
        }
        
        response = await self.client.request(message)
        if response:
            return response.get('data')
        return None
    
    async def get_system_status(self) -> Optional[Dict[str, Any]]:
        """获取系统状态"""
        return await self.get_status("system")
    
    async def get_flows_status(self) -> Optional[Dict[str, Any]]:
        """获取流程图状态"""
        return await self.get_status("flows")
    
    async def get_plugins_status(self) -> Optional[Dict[str, Any]]:
        """获取插件状态"""
        return await self.get_status("plugins")

# 便捷函数
async def create_client(host: str = "localhost", port: int = 8082) -> FlowDataClient:
    """创建客户端"""
    client = FlowDataClient(host, port)
    await client.connect()
    return client

async def register_and_execute_flow(flow_definition: Dict[str, Any], 
                                  inputs: Dict[str, Any] = None,
                                  host: str = "localhost", 
                                  port: int = 8082) -> Dict[str, Any]:
    """注册并执行流程图的便捷函数"""
    client = await create_client(host, port)
    
    try:
        # 注册流程图
        flow_id = await client.register_flow(flow_definition)
        print(f"流程图注册成功，ID: {flow_id}")
        
        # 执行流程图
        execution_id = await client.execute_flow(flow_id, inputs)
        print(f"流程图执行开始，执行ID: {execution_id}")
        
        return {
            'flow_id': flow_id,
            'execution_id': execution_id
        }
        
    finally:
        await client.disconnect()

# 示例使用
async def example_usage():
    """示例使用"""
    # 创建客户端
    client = await create_client()
    
    try:
        # 获取系统状态
        status = await client.get_system_status()
        print("系统状态:", json.dumps(status, indent=2, ensure_ascii=False))
        
        # 获取插件状态
        plugins_status = await client.get_plugins_status()
        print("插件状态:", json.dumps(plugins_status, indent=2, ensure_ascii=False))
        
    finally:
        await client.disconnect()

if __name__ == "__main__":
    # 运行示例
    asyncio.run(example_usage())
