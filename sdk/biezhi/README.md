# Biezhi SDK 0.1.0

一个专为 FlowData Core（Biezhi 项目）设计的 Python SDK，旨在帮助开发者创建与核心系统交互的插件。

## 功能特性

- **数据通信**：支持发送和接收数据到/从核心系统
- **日志记录**：集成日志系统，支持多级别日志
- **异步支持**：基于 asyncio 的异步编程模型
- **错误处理**：完善的异常处理和错误恢复机制
- **配置管理**：支持环境变量配置

## 安装

SDK 随 `flowdata-core` pip 包一起分发，插件在核心环境中运行时自动可用。

对于独立开发或测试，可通过以下命令安装：

```bash
pip install flowdata-core
```

## 快速开始

### 基本使用

```python
from biezhi import send_data, receive_data, log_message, info, error

async def my_plugin():
    try:
        # 记录插件启动
        await info("插件启动")
        
        # 接收输入数据
        input_data = await receive_data()
        await info(f"接收到数据: {input_data}")
        
        # 处理数据
        result = {"processed": input_data.get("input", "") + "_processed"}
        
        # 发送结果
        await send_data(result)
        await info("处理完成")
        
        return result
        
    except Exception as e:
        await error(f"插件执行出错: {str(e)}")
        raise
```

### 运行插件

```python
import asyncio

if __name__ == "__main__":
    result = asyncio.run(my_plugin())
    print(f"结果: {result}")
```

## API 参考

### 核心函数

#### `send_data(data: dict)`

发送数据到核心系统或其他插件。

**参数：**
- `data`: 要发送的数据字典（需为 JSON 可序列化格式）

**示例：**
```python
await send_data({"result": "success", "data": [1, 2, 3]})
```

#### `receive_data()`

从核心系统接收输入数据。

**返回：**
- 接收到的数据字典

**示例：**
```python
input_data = await receive_data()
print(f"接收到: {input_data}")
```

#### `log_message(level: str, message: str, **kwargs)`

记录日志消息。

**参数：**
- `level`: 日志级别（debug, info, warning, error）
- `message`: 日志消息
- `**kwargs`: 额外的日志数据

**示例：**
```python
await log_message("info", "处理开始", input_size=100, user_id="123")
```

### 便捷日志函数

#### `debug(message: str, **kwargs)`
记录调试日志

#### `info(message: str, **kwargs)`
记录信息日志

#### `warning(message: str, **kwargs)`
记录警告日志

#### `error(message: str, **kwargs)`
记录错误日志

### 连接管理

#### `close_connection()`

关闭与核心系统的连接。

**示例：**
```python
await close_connection()
```

## 配置

SDK 支持通过环境变量进行配置：

### 环境变量

- `FLOWDATA_CORE_HOST`: 核心系统主机地址（默认：localhost）
- `FLOWDATA_PLUGIN_PORT`: 插件通信端口（默认：12345）

### 配置示例

```bash
export FLOWDATA_CORE_HOST="192.168.1.100"
export FLOWDATA_PLUGIN_PORT="8080"
```

## 错误处理

SDK 定义了多种异常类型，帮助开发者处理不同场景的错误：

### 异常类型

- `BiezhiError`: 基础异常类
- `BiezhiConnectionError`: 连接相关异常
- `BiezhiDataError`: 数据处理异常
- `BiezhiTimeoutError`: 超时异常
- `BiezhiSerializationError`: 序列化异常
- `BiezhiDeserializationError`: 反序列化异常

### 错误处理示例

```python
from biezhi.exceptions import BiezhiConnectionError, BiezhiTimeoutError

async def robust_plugin():
    try:
        data = await receive_data()
        # 处理数据...
        
    except BiezhiConnectionError as e:
        await error(f"连接失败: {e}")
        # 尝试重连或退出
        
    except BiezhiTimeoutError as e:
        await error(f"操作超时: {e}")
        # 处理超时情况
        
    except Exception as e:
        await error(f"未知错误: {e}")
        # 处理其他错误
```

## 开发指南

### 插件结构

推荐的插件目录结构：

```
my_plugin/
├── main.py              # 插件主逻辑
├── plugin.yaml          # 插件元数据
├── requirements.txt     # 插件依赖
└── README.md           # 插件说明
```

### 最佳实践

1. **异步编程**：所有 SDK 函数都是异步的，使用 `await` 调用
2. **错误处理**：在 `try-except` 块中捕获异常，记录错误日志
3. **资源管理**：使用 `close_connection()` 清理连接资源
4. **日志记录**：在关键点记录日志，便于调试和监控
5. **数据验证**：验证输入数据的格式和内容

### 性能优化

- 避免频繁的连接/断开操作
- 合理设置超时时间
- 限制发送数据的大小
- 使用异步上下文管理器管理连接

## 测试

### 运行测试

```bash
# 安装测试依赖
pip install pytest pytest-asyncio pytest-mock

# 运行测试
pytest tests/
```

### 测试覆盖率

```bash
pip install pytest-cov
pytest --cov=biezhi tests/
```

## 示例插件

查看 `examples/` 目录中的完整示例：

- `simple_plugin.py`: 基本的数据处理插件
- 更多示例请参考 FlowData Core 文档

## 故障排除

### 常见问题

1. **连接失败**
   - 检查核心系统是否运行
   - 验证端口配置
   - 检查网络连接

2. **数据发送失败**
   - 确保数据为 JSON 可序列化格式
   - 检查数据大小是否超限
   - 验证连接状态

3. **超时错误**
   - 增加超时时间配置
   - 检查网络延迟
   - 优化数据处理逻辑

### 调试模式

启用详细日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 版本历史

### 0.1.0 (当前版本)
- 基础通信功能
- TCP socket 支持
- 日志记录系统
- 异常处理机制

### 计划中的功能
- 状态报告功能
- 上下文访问
- WebSocket 支持
- gRPC 协议支持

## 贡献

欢迎贡献代码和提出建议！

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 创建 Pull Request

## 许可证

MIT License - 详见 LICENSE 文件

## 支持

如有问题或需要帮助，请：

1. 查看本文档
2. 搜索 GitHub Issues
3. 创建新的 Issue
4. 联系开发团队
