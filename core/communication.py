import asyncio
import json
import socket
from typing import Dict, Any, Optional, Callable, List
from abc import ABC, abstractmethod
from .utils.logger import get_logger

logger = get_logger(__name__)

class Communicator(ABC):
    """通信协议抽象基类"""
    
    @abstractmethod
    async def start(self) -> None:
        """启动通信服务"""
        pass
    
    @abstractmethod
    async def stop(self) -> None:
        """停止通信服务"""
        pass
    
    @abstractmethod
    async def send(self, message: Dict[str, Any]) -> bool:
        """发送消息"""
        pass

class SocketCommunicator(Communicator):
    """Socket 通信器"""
    
    def __init__(self, host: str = "localhost", port: int = 8082):
        self.host = host
        self.port = port
        self.server = None
        self.clients: List[socket.socket] = []
        self.message_handlers: Dict[str, Callable] = {}
        self.running = False
        
        logger.info(f"Socket 通信器初始化完成，地址: {host}:{port}")
    
    async def start(self) -> None:
        """启动 Socket 服务"""
        try:
            self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server.bind((self.host, self.port))
            self.server.listen(5)
            self.server.setblocking(False)
            
            self.running = True
            logger.info(f"Socket 服务启动成功，监听地址: {self.host}:{self.port}")
            
            asyncio.create_task(self._accept_clients())
            
        except Exception as e:
            logger.error(f"启动 Socket 服务失败: {str(e)}")
            raise
    
    async def stop(self) -> None:
        """停止 Socket 服务"""
        self.running = False
        
        for client in self.clients:
            try:
                client.close()
            except:
                pass
        self.clients.clear()
        
        if self.server:
            try:
                self.server.close()
            except:
                pass
        
        logger.info("Socket 服务已停止")
    
    async def _accept_clients(self) -> None:
        """接受客户端连接"""
        while self.running:
            try:
                client, address = await asyncio.get_event_loop().sock_accept(self.server)
                self.clients.append(client)
                logger.info(f"客户端连接: {address}")
                
                asyncio.create_task(self._handle_client(client, address))
                
            except Exception as e:
                if self.running:
                    logger.error(f"接受客户端连接失败: {str(e)}")
                await asyncio.sleep(0.1)
    
    async def _handle_client(self, client: socket.socket, address: tuple) -> None:
        """处理客户端消息"""
        try:
            while self.running:
                data = await asyncio.get_event_loop().sock_recv(client, 1024)
                if not data:
                    break
                
                try:
                    message = json.loads(data.decode('utf-8'))
                    await self._process_message(message, client)
                except json.JSONDecodeError:
                    logger.warning(f"收到无效的 JSON 消息: {data}")
                
        except Exception as e:
            logger.error(f"处理客户端 {address} 消息失败: {str(e)}")
        finally:
            if client in self.clients:
                self.clients.remove(client)
            try:
                client.close()
            except:
                pass
            logger.info(f"客户端断开连接: {address}")
    
    async def _process_message(self, message: Dict[str, Any], client: socket.socket) -> None:
        """处理消息"""
        try:
            message_type = message.get('type')
            if message_type in self.message_handlers:
                handler = self.message_handlers[message_type]
                response = await handler(message, client)
                if response:
                    await self.send_to_client(client, response)
            else:
                logger.warning(f"未知的消息类型: {message_type}")
                
        except Exception as e:
            logger.error(f"处理消息失败: {str(e)}")
            error_response = {
                'type': 'error',
                'error': str(e)
            }
            await self.send_to_client(client, error_response)
    
    async def send_to_client(self, client: socket.socket, message: Dict[str, Any]) -> bool:
        """向指定客户端发送消息"""
        try:
            data = json.dumps(message).encode('utf-8')
            await asyncio.get_event_loop().sock_sendall(client, data)
            return True
        except Exception as e:
            logger.error(f"发送消息到客户端失败: {str(e)}")
            return False
    
    async def send(self, message: Dict[str, Any]) -> bool:
        """广播消息到所有客户端"""
        if not self.clients:
            return False
        
        success_count = 0
        for client in self.clients[:]:
            try:
                if await self.send_to_client(client, message):
                    success_count += 1
            except:
                self.clients.remove(client)
        
        return success_count > 0
    
    def register_handler(self, message_type: str, handler: Callable) -> None:
        """注册消息处理器"""
        self.message_handlers[message_type] = handler
        logger.info(f"注册消息处理器: {message_type}")
    
    def get_status(self) -> Dict[str, Any]:
        """获取状态信息"""
        return {
            'type': 'socket',
            'host': self.host,
            'port': self.port,
            'running': self.running,
            'client_count': len(self.clients),
            'handlers': list(self.message_handlers.keys())
        }

class CommunicationManager:
    """通信管理器"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.communicators: Dict[str, Communicator] = {}
        self.logger = get_logger(__name__)
        
        logger.info("通信管理器初始化完成")
    
    async def start_all(self) -> None:
        """启动所有通信服务"""
        try:
            if 'socket' in self.config:
                socket_config = self.config['socket']
                socket_comm = SocketCommunicator(
                    host=socket_config.get('host', 'localhost'),
                    port=socket_config.get('port', 8082)
                )
                await socket_comm.start()
                self.communicators['socket'] = socket_comm
            
            logger.info(f"所有通信服务启动完成，共 {len(self.communicators)} 个")
            
        except Exception as e:
            logger.error(f"启动通信服务失败: {str(e)}")
            raise
    
    async def stop_all(self) -> None:
        """停止所有通信服务"""
        for name, communicator in self.communicators.items():
            try:
                await communicator.stop()
                logger.info(f"通信服务 {name} 已停止")
            except Exception as e:
                logger.error(f"停止通信服务 {name} 失败: {str(e)}")
        
        self.communicators.clear()
        logger.info("所有通信服务已停止")
    
    def get_communicator(self, name: str) -> Optional[Communicator]:
        """获取指定的通信器"""
        return self.communicators.get(name)
    
    async def broadcast(self, message: Dict[str, Any], communicator_type: str = None) -> bool:
        """广播消息"""
        if communicator_type:
            communicator = self.communicators.get(communicator_type)
            if communicator:
                return await communicator.send(message)
            return False
        else:
            success = False
            for communicator in self.communicators.values():
                if await communicator.send(message):
                    success = True
            return success
    
    def register_handler(self, communicator_type: str, message_type: str, handler: Callable) -> None:
        """注册消息处理器"""
        communicator = self.communicators.get(communicator_type)
        if communicator and hasattr(communicator, 'register_handler'):
            communicator.register_handler(message_type, handler)
            logger.info(f"在 {communicator_type} 上注册消息处理器: {message_type}")
        else:
            logger.warning(f"通信器 {communicator_type} 不存在或不支持处理器注册")
    
    def get_status(self) -> Dict[str, Any]:
        """获取所有通信器状态"""
        status = {}
        for name, communicator in self.communicators.items():
            status[name] = communicator.get_status()
        return status
