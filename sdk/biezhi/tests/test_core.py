"""
Biezhi SDK 核心功能测试
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from ..core import SocketClient, send_data, receive_data, log_message
from ..exceptions import (
    BiezhiConnectionError,
    BiezhiDataError,
    BiezhiTimeoutError,
    BiezhiSerializationError,
    BiezhiDeserializationError
)


class TestSocketClient:
    """SocketClient 类测试"""
    
    @pytest.fixture
    def client(self):
        """创建测试客户端实例"""
        return SocketClient(host="localhost", port=12345, timeout=5.0)
    
    @pytest.mark.asyncio
    async def test_init(self, client):
        """测试初始化"""
        assert client.host == "localhost"
        assert client.port == 12345
        assert client.timeout == 5.0
        assert not client._connected
        assert client.reader is None
        assert client.writer is None
    
    @pytest.mark.asyncio
    async def test_connect_success(self, client):
        """测试成功连接"""
        mock_reader = Mock()
        mock_writer = Mock()
        
        with patch('asyncio.open_connection', new_callable=AsyncMock) as mock_open:
            mock_open.return_value = (mock_reader, mock_writer)
            
            await client.connect()
            
            assert client._connected
            assert client.reader == mock_reader
            assert client.writer == mock_writer
            mock_open.assert_called_once_with("localhost", 12345)
    
    @pytest.mark.asyncio
    async def test_connect_timeout(self, client):
        """测试连接超时"""
        with patch('asyncio.open_connection', new_callable=AsyncMock) as mock_open:
            mock_open.side_effect = asyncio.TimeoutError()
            
            with pytest.raises(BiezhiTimeoutError) as exc_info:
                await client.connect()
            
            assert "连接超时" in str(exc_info.value)
            assert exc_info.value.timeout == 5.0
    
    @pytest.mark.asyncio
    async def test_connect_refused(self, client):
        """测试连接被拒绝"""
        with patch('asyncio.open_connection', new_callable=AsyncMock) as mock_open:
            mock_open.side_effect = ConnectionRefusedError()
            
            with pytest.raises(BiezhiConnectionError) as exc_info:
                await client.connect()
            
            assert "连接被拒绝" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_disconnect(self, client):
        """测试断开连接"""
        mock_writer = Mock()
        mock_writer.wait_closed = AsyncMock()
        client.writer = mock_writer
        client._connected = True
        
        await client.disconnect()
        
        assert not client._connected
        assert client.reader is None
        assert client.writer is None
        mock_writer.close.assert_called_once()
        mock_writer.wait_closed.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_send_data_success(self, client):
        """测试成功发送数据"""
        mock_writer = Mock()
        mock_writer.drain = AsyncMock()
        client.writer = mock_writer
        client._connected = True
        
        test_data = {"test": "data"}
        await client.send(test_data)
        
        # 验证数据被正确序列化和发送
        mock_writer.write.assert_called_once()
        mock_writer.drain.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_send_data_auto_connect(self, client):
        """测试发送数据时自动连接"""
        mock_reader = Mock()
        mock_writer = Mock()
        mock_writer.drain = AsyncMock()
        
        with patch.object(client, 'connect', new_callable=AsyncMock) as mock_connect:
            mock_connect.return_value = None
            # 模拟连接后的状态
            client.reader = mock_reader
            client.writer = mock_writer
            client._connected = False  # 设置为未连接状态，这样会触发自动连接
            
            await client.send({"test": "data"})
            
            mock_connect.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_receive_data_success(self, client):
        """测试成功接收数据"""
        test_message = '{"type": "data", "value": "test"}'
        mock_reader = Mock()
        mock_reader.readline = AsyncMock()
        mock_reader.readline.return_value = test_message.encode('utf-8')
        client.reader = mock_reader
        client._connected = True
        
        result = await client.receive()
        
        assert result == {"type": "data", "value": "test"}
    
    @pytest.mark.asyncio
    async def test_receive_data_timeout(self, client):
        """测试接收数据超时"""
        mock_reader = Mock()
        client.reader = mock_reader
        client._connected = True
        
        with patch('asyncio.wait_for', new_callable=AsyncMock) as mock_wait:
            mock_wait.side_effect = asyncio.TimeoutError()
            
            with pytest.raises(BiezhiTimeoutError) as exc_info:
                await client.receive()
            
            assert "接收数据超时" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_context_manager(self, client):
        """测试异步上下文管理器"""
        with patch.object(client, 'connect', new_callable=AsyncMock) as mock_connect:
            with patch.object(client, 'disconnect', new_callable=AsyncMock) as mock_disconnect:
                async with client:
                    mock_connect.assert_called_once()
                
                mock_disconnect.assert_called_once()


class TestCoreFunctions:
    """核心功能函数测试"""
    
    @pytest.mark.asyncio
    async def test_send_data(self):
        """测试 send_data 函数"""
        with patch('biezhi.core._get_client') as mock_get_client:
            mock_client = Mock()
            mock_client.send = AsyncMock()
            mock_get_client.return_value = mock_client
            
            test_data = {"test": "value"}
            await send_data(test_data)
            
            mock_client.send.assert_called_once()
            call_args = mock_client.send.call_args[0][0]
            assert call_args["type"] == "data"
            assert "timestamp" in call_args
            assert call_args["data"] == test_data
    
    @pytest.mark.asyncio
    async def test_receive_data(self):
        """测试 receive_data 函数"""
        with patch('biezhi.core._get_client') as mock_get_client:
            mock_client = Mock()
            mock_client.receive = AsyncMock()
            mock_client.receive.return_value = {"type": "data", "data": {"test": "value"}}
            mock_get_client.return_value = mock_client
            
            result = await receive_data()
            
            assert result == {"test": "value"}
    
    @pytest.mark.asyncio
    async def test_log_message(self):
        """测试 log_message 函数"""
        with patch('biezhi.core._get_client') as mock_get_client:
            mock_client = Mock()
            mock_get_client.return_value = mock_client
            
            await log_message("info", "测试消息", extra="数据")
            
            mock_client.send.assert_called_once()
            call_args = mock_client.send.call_args[0][0]
            assert call_args["type"] == "log"
            assert call_args["level"] == "info"
            assert call_args["message"] == "测试消息"
            assert call_args["data"]["extra"] == "数据"


class TestDataSerialization:
    """数据序列化测试"""
    
    def test_serialize_valid_data(self):
        """测试有效数据序列化"""
        client = SocketClient()
        test_data = {"string": "test", "number": 123, "list": [1, 2, 3]}
        
        result = client._serialize_data(test_data)
        parsed = json.loads(result)
        
        assert parsed == test_data
    
    def test_serialize_invalid_data(self):
        """测试无效数据序列化"""
        client = SocketClient()
        
        # 使用一个包含 lambda 函数的字典，这会导致序列化失败
        invalid_data = {"func": lambda x: x * 2}
        
        with pytest.raises(BiezhiSerializationError):
            client._serialize_data(invalid_data)
    
    def test_deserialize_valid_json(self):
        """测试有效 JSON 反序列化"""
        client = SocketClient()
        valid_json = '{"test": "value", "number": 42}'
        
        result = client._deserialize_data(valid_json)
        
        assert result == {"test": "value", "number": 42}
    
    def test_deserialize_invalid_json(self):
        """测试无效 JSON 反序列化"""
        client = SocketClient()
        invalid_json = '{"test": "value", "number": 42'  # 缺少闭合括号
        
        with pytest.raises(BiezhiDeserializationError):
            client._deserialize_data(invalid_json)


if __name__ == "__main__":
    pytest.main([__file__])
