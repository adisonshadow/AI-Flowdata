# Biezhi SDK - 插件开发接口

## 概述

`biezhi` 是一个专为 FlowData Core（Biezhi 项目）设计的 Python SDK，旨在帮助开发者创建与核心系统交互的插件。它提供了简洁、标准化的接口，用于插件与核心系统的通信、访问上下文服务（如 AI 模型、数据存储）、记录日志、报告状态以及处理数据交换。SDK 支持本地和远程插件，适配核心系统的异步架构和通信协议（HTTP、WebSocket、TCP socket，未来支持 gRPC）。

本文件详细说明了 SDK 的功能、使用方法和开发细节，确保开发者能够快速构建高效、可靠的插件。

## 用途

`biezhi` 的主要功能包括：
- **发送和接收数据**：通过 TCP socket（本地插件）或其他协议（HTTP、未来 gRPC）与核心或其他插件通信。
- **日志记录**：支持调试、信息、警告和错误级别的日志输出，集成到核心的日志系统中。
- **状态报告**：更新插件的运行状态（如运行中、繁忙、错误、拥堵），支持实时监控。
- **上下文访问**：通过核心的上下文层调用 AI 服务、查询数据存储或使用注册工具。
- **兼容性**：与核心的异步运行时和沙箱环境无缝协作，确保安全性和高效性。

## 安装

`biezhi` 随 `flowdata-core` pip 包一起分发，插件在核心环境中运行时自动可用。对于独立开发或测试，可通过以下命令安装：

```bash
pip install flowdata-core
```

在插件的 `requirements.txt` 中需包含 `flowdata-core` 以确保 SDK 可用。

## 核心组件

SDK 提供以下关键功能，通过 `from biezhi import ...` 导入：

1. **`send_data(data: dict)`**：将计算或处理后的数据发送到核心或其他插件。
2. **`receive_data()`**：接收发送到插件的输入数据。
3. **`logging` 模块**：记录日志（支持 `debug`、`info`、`warning`、`error` 级别）。
4. **`report_status(status: str)`**：更新插件运行状态（如 `idle`、`running`、`error`、`busy`、`congested`）。
5. **`get_context()`**：获取核心上下文，访问 AI 服务、数据存储或工具注册表。

## 使用说明

### 导入 SDK
```python
from biezhi import send_data, receive_data, report_status, get_context
import logging
```

### 1. 发送数据
`send_data` 函数将处理后的数据发送到核心或下游插件，使用插件配置的通信协议（本地插件默认为 TCP socket）。

```python
async def process_data(inputs: dict):
    result = {"processed": inputs["raw_data"] + "_transformed"}
    await send_data(result)
    logging.info("Data sent successfully")
    return result
```

- **参数**：
  - `data: dict`：要发送的数据（需为 JSON 可序列化格式）。
- **注意**：
  - 自动使用插件配置的协议（socket、HTTP 或未来 gRPC）。
  - 本地插件通过核心的 TCP socket 服务器通信。
  - 确保数据量适中，避免阻塞通信通道。

### 2. 接收数据
`receive_data` 函数获取发送到插件的输入数据。

```python
async def fetch_input():
    data = await receive_data()
    logging.debug(f"Received data: {data}")
    return data.get("raw_data", [])
```

- **返回值**：字典，包含接收到的数据。
- **注意**：
  - 函数会阻塞直到数据到达或超时（超时时间由核心配置）。
  - 数据自动反序列化为 Python 字典，方便处理。

### 3. 记录日志
使用 Python 标准的 `logging` 模块记录日志，支持多种日志级别。

```python
async def execute_plugin(inputs: dict):
    logging.info("Plugin execution started")
    try:
        result = await process_data(inputs)
        logging.debug(f"Processed data: {result}")
        return result
    except Exception as e:
        logging.error(f"Error processing data: {str(e)}")
        raise
```

- **日志级别**：
  - `logging.debug("调试信息")`：默认不显示，用于详细调试信息
  - `logging.info("普通信息")`：显示信息，用于一般操作记录
  - `logging.warning("警告信息")`：显示警告，用于潜在问题提醒
  - `logging.error("错误信息")`：显示错误，用于错误情况记录
- **注意**：
  - 日志会通过核心的日志系统记录到文件或控制台，并可通过 WebSocket 实时推送。
  - 建议在调试时使用 `debug` 级别，生产环境中使用 `info` 或更高。

### 4. 报告状态
`report_status` 函数更新插件的运行状态，供核心监控和 UI 显示。

```python
async def execute_plugin(inputs: dict):
    await report_status("running")
    try:
        data = await fetch_input()
        if len(data) > 1000:
            await report_status("congested")
            logging.warning("Input data size exceeds threshold")
        result = await process_data(data)
        await report_status("idle")
        return result
    except Exception:
        await report_status("error")
        raise
```

- **参数**：
  - `status: str`：状态值（如 `idle`、`running`、`busy`、`error`、`congested`）。
- **注意**：
  - 状态更新会通过核心的 `Scheduler` 记录，并通过 WebSocket 推送给 UI。
  - 建议在关键执行点（如开始、结束、异常）调用。

### 5. 获取上下文
`get_context` 函数提供对核心上下文层的访问，支持调用 AI 服务、数据存储或注册工具。

```python
async def analyze_data(inputs: dict):
    context = get_context()
    
    # 调用 AI 服务
    ai_response = await context.call_ai(
        provider="openai",
        model="gpt-4",
        prompt="分析以下数据...",
        data=inputs
    )
    logging.info(f"AI response: {ai_response}")
    
    # 存储数据到 Redis
    await context.store_data(
        provider="redis",
        key="analysis:latest",
        data=ai_response,
        ttl=3600
    )
    
    return ai_response
```

- **返回值**：上下文对象，提供 `call_ai`、`store_data`、`query_data` 和 `call_tool` 方法。
- **注意**：
  - 上下文方法基于 MCP 协议，抽象了工具调用细节。
  - 确保上下文配置（如 AI 提供者、数据存储）在核心中已正确设置。

## 开发指南

### SDK 架构
`biezhi` 设计为轻量级模块，集成到插件运行时环境中。核心实现位于 `biezhi/core.py`，主要包括以下组件：

- **SocketClient**：处理本地插件的 TCP socket 通信。
- **ContextClient**：封装上下文访问，连接核心的 `ContextLayer`。
- **LoggingClient**：桥接核心的日志系统。
- **StatusClient**：管理状态更新，集成到核心的 `Scheduler`。

### 实现细节

#### 1. SocketClient (通信)
负责插件与核心的数据交换，使用异步 TCP socket 通信。

```python
# biezhi/core.py
import asyncio
import json
from typing import Dict, Optional

class SocketClient:
    def __init__(self, host: str = "localhost", port: int = 0):
        self.host = host
        self.port = port  # 由核心动态分配
        self.reader = None
        self.writer = None

    async def connect(self):
        self.reader, self.writer = await asyncio.open_connection(self.host, self.port)

    async def send(self, data: str):
        if not self.writer:
            await self.connect()
        self.writer.write(data.encode() + b"\n")
        await self.writer.drain()

    async def receive(self) -> str:
        if not self.reader:
            await self.connect()
        data = await self.reader.readline()
        return data.decode().strip()

async def send_data(data: Dict):
    client = SocketClient(host="localhost", port=12345)  # 端口从环境变量或配置获取
    await client.send(json.dumps(data))

async def receive_data() -> Dict:
    client = SocketClient(host="localhost", port=12345)
    data = await client.receive()
    return json.loads(data)
```

- **开发注意**：
  - 端口由核心动态分配，插件应从环境变量（如 `FLOWDATA_PLUGIN_PORT`）或配置获取。
  - 数据需为 JSON 可序列化格式，建议限制数据大小以避免拥堵。
  - 未来将支持 gRPC 和内存共享，保持 API 兼容。

#### 2. LoggingClient (日志)
桥接核心的日志系统，支持多级别日志。

```python
# biezhi/core.py
import logging

# 配置插件日志记录器
logger = logging.getLogger("plugin")
logger.setLevel(logging.DEBUG)

# 使用标准 logging 模块
# logging.debug("调试信息")    # 默认不显示
# logging.info("普通信息")     # 显示信息  
# logging.warning("警告信息")  # 显示警告
# logging.error("错误信息")    # 显示错误
```

- **开发注意**：
  - 日志级别由核心配置（`config.yaml` 中的 `LOG_LEVEL`）控制。
  - 插件开发者应在关键点（如执行开始、错误发生）记录日志。
  - 日志会通过核心的 WebSocket 推送给 UI。

#### 3. StatusClient (状态)
更新插件状态，集成到核心的 `Scheduler`。

```python
# biezhi/core.py
async def report_status(status: str):
    client = SocketClient(host="localhost", port=12345)
    await client.send(json.dumps({"command": "status", "status": status}))
```

- **开发注意**：
  - 状态值应符合核心定义（`idle`, `running`, `busy`, `error`, `congested`）。
  - 频繁更新状态可能影响性能，建议在关键状态变化时调用。

#### 4. ContextClient (上下文)
提供对核心上下文层的访问，支持 AI、数据存储和工具调用。

```python
# biezhi/core.py
from flowdata_core.context import Context

def get_context() -> Context:
    return Context()
```

- **开发注意**：
  - 上下文对象由核心初始化，包含 `call_ai`、`store_data`、`query_data` 和 `call_tool` 方法。
  - 确保核心配置了所需的 AI 提供者或数据存储（如 Redis、PostgreSQL）。
  - 调用 AI 或存储时，需处理可能的超时或连接错误。

### 插件开发示例
以下是一个完整的新闻翻译插件，展示 SDK 的使用：

```python
# plugins/news_translator/main.py
from flowdata_core.plugin import Plugin, PluginConfig
from biezhi import send_data, receive_data, report_status, get_context
import logging
from datetime import datetime

class NewsTranslatorPlugin(Plugin):
    def __init__(self, config: PluginConfig):
        super().__init__(config)
        self.name = "news_translator"
        self.version = "1.0.0"

    async def execute(self, inputs: dict, config: dict) -> dict:
        await report_status("running")
        log_message("info", "NewsTranslatorPlugin started")

        try:
                    # 接收输入数据
        news_data = await receive_data()
        logging.debug(f"Received {len(news_data)} news items")

            # 获取上下文并调用 AI
            context = get_context()
            target_lang = config.get("target_language", "en")
            translated_data = []
            for item in news_data:
                response = await context.call_ai(
                    provider="openai",
                    model="gpt-4",
                    prompt=f"Translate to {target_lang}: {item['text']}",
                    data=item
                )
                translated_data.append(response)

            # 发送结果
            result = {
                "translated_news": translated_data,
                "metadata": {
                    "source_count": len(news_data),
                    "target_language": target_lang,
                    "timestamp": datetime.now().isoformat()
                }
            }
            await send_data(result)
            logging.info("Translation completed")

            # 存储到 Redis
            await context.store_data(
                provider="redis",
                key=f"translated_news:{target_lang}",
                data=result,
                ttl=3600
            )

            await report_status("idle")
            return result

        except Exception as e:
            logging.error(f"Error in translation: {str(e)}")
            await report_status("error")
            raise

# 插件配置 (plugin.yaml)
plugin:
  name: "news_translator"
  version: "1.0.0"
  type: "processor"
  inputs:
    - name: "news_data"
      type: "list"
      description: "新闻数据列表"
  outputs:
    - name: "translated_news"
      type: "list"
      description: "翻译后的新闻数据"
  config:
    target_language:
      type: "string"
      default: "en"
      enum: ["en", "zh", "ja", "ko"]
    ai_model:
      type: "string"
      default: "gpt-4"
      enum: ["gpt-4", "gpt-3.5", "claude-3"]
```

### 插件目录结构
```
plugins/news_translator/
├── main.py              # 插件主逻辑
├── plugin.yaml          # 插件元数据
└── requirements.txt     # 插件依赖
```

## 开发注意事项

1. **异步编程**：
   - 所有 SDK 函数（如 `send_data`、`receive_data`）均为异步，使用 `await` 调用。
   - 确保插件逻辑基于 `asyncio`，避免阻塞操作。

2. **安全性**：
   - 插件运行在核心的沙箱环境中，限制不安全操作（如 `open`、`exec`）。
   - 避免在插件中直接访问文件系统或网络，使用 SDK 提供的接口。

3. **通信效率**：
   - 本地插件使用 TCP socket 通信，建议限制数据包大小（<1MB）。
   - 未来支持 gRPC 和内存共享时，需适配新的通信方式。

4. **错误处理**：
   - 在 `try-except` 块中捕获异常，使用 `logging.error()` 记录。
   - 更新状态为 `error` 以通知核心和 UI。

5. **日志级别**：
   - 使用 `logging.debug()` 记录详细调试信息，生产环境中优先使用 `logging.info()` 或 `logging.warning()`。
   - 避免频繁记录大块数据，影响性能。

6. **上下文依赖**：
   - 调用 `get_context` 前，确保核心已配置相关服务（如 AI 提供者、数据存储）。
   - 处理上下文调用可能出现的超时或配置错误。

7. **日志记录**：
   - 在 `try-except` 块中捕获异常，使用 `logging.error()` 记录。
   - 更新状态为 `error` 以通知核心和 UI。

## 版本兼容性

- **0.1 (MVP)**：支持 `send_data`、`receive_data` 和 `log_message`，仅限 TCP socket 通信。
- **0.2**：新增 `report_status` 和 `get_context`，支持 WebSocket 状态推送和多 AI 配置。
- **0.3**：扩展支持 gRPC 和内存共享通信，优化上下文调用性能，添加跨语言 SDK 模板。

## 测试和调试

### 测试插件
```python
# tests/test_plugin.py
import asyncio
from flowdata_core import FlowDataCore
from biezhi import send_data, receive_data, log_message, report_status

async def test_plugin():
    core = FlowDataCore(debug=True)
    await core.start()
    
    # 模拟输入数据
    test_data = {"raw_data": "test input"}
    await send_data(test_data)
    
    # 验证接收
    received = await receive_data()
    assert received == test_data
    
    # 测试日志和状态
    logging.info("Test plugin running")
    await report_status("running")
    
    await core.stop()

if __name__ == "__main__":
    asyncio.run(test_plugin())
```

### 调试
- 启用核心的调试模式：`core = FlowDataCore(debug=True)`。
- 设置日志级别为 `DEBUG`：`await core.set_log_level(logging.DEBUG)`。
- 检查 `flowdata.log` 文件或 WebSocket 推送的日志。

## 贡献指南
1. Fork `biezhi` 仓库（包含在 `flowdata-core` 项目中）。
2. 创建功能分支（`git checkout -b feature/sdk-enhancement`）。
3. 修改 `biezhi/core.py` 或添加新功能。
4. 编写单元测试（使用 `pytest`）。
5. 提交 Pull Request，说明功能和测试覆盖。

## 许可证
MIT License - 详见 LICENSE 文件。

---

### 文档说明
1. **功能整合**：
   - 规范化您的建议功能为 `send_data`、`receive_data`、`log_message`、`report_status` 和 `get_context`，确保命名清晰且符合 Python 惯例。
   - 每个功能都有详细的代码示例和参数说明，方便开发者快速上手。

2. **使用说明**：
   - 提供完整的使用示例，包括插件开发、配置和测试代码。
   - 强调异步编程和错误处理，确保插件健壮性。

3. **开发细节**：
   - 详细描述 SDK 实现（`SocketClient`、`LoggingClient` 等），与 `README.md` 中的架构保持一致。
   - 说明通信机制（TCP socket）、日志集成和上下文访问的实现细节。
   - 提供版本兼容性说明，匹配 `README.md` 的版本规划（0.1、0.2、0.3）。

4. **开发者友好**：
   - 结构化文档，包含代码、配置和目录结构示例。
   - 添加测试和调试指南，方便在 Cursor 等工具中开发。
   - 提供贡献指南，鼓励社区扩展 SDK（如支持跨语言插件）。
