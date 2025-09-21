
# FlowData Core - 核心调度和计算中心

## 概述

FlowData Core 是 FlowData 平台（又名 Biezhi 项目）的核心调度和计算引擎，负责管理有向无环图（DAG）流程图、插件实例、数据流调度、计算执行以及 AI 模型调用。设计参考了 AI 应用的 MCP (Model Context Protocol) 协议理念，提供统一的上下文管理和工具调用接口。核心基于 Python 3.8+，使用异步编程（asyncio）实现高效并发任务处理，支持模块化、可扩展性和安全性。

FlowData Core 提供以下功能：
- **流程图管理**：解析、验证和管理 DAG 流程图。
- **插件系统**：支持本地和远程插件的注册、实例化及热更新。
- **数据流调度**：智能调度，支持并行和串行执行。
- **计算执行**：内置 Python 沙箱运行时，确保安全执行。
- **AI 集成**：支持多 AI 配置（如 OpenAI、Anthropic）调用。
- **通信协议**：支持 HTTP、WebSocket 和 TCP socket，未来扩展 gRPC 和内存共享。
- **实时监控**：通过 WebSocket 推送日志和状态。

FlowData Core 可作为 pip 包分发，支持 Docker 和集群部署，适用于数据处理、分析和报告生成等场景。

## 版本规划

### 版本 0.1 - MVP
- **目标**：实现核心功能，提供最小可行产品（MVP），支持基本 DAG 执行和插件调用。
- **功能**：
  - 流程图管理：支持 YAML 格式的 DAG 定义、解析和执行。
  - 插件管理：支持本地 Python 插件加载和运行（`local_package` 类型）。
  - 调度器：基本拓扑排序和串行执行。
  - 运行时：内置 Python 沙箱，限制不安全操作（如 `open`, `exec`）。
  - 通信：支持 HTTP API（FastAPI）和本地 TCP socket 通信。
  - AI 集成：支持单一 AI 配置（如 OpenAI GPT-4）。
  - 日志：基本日志记录（文件和控制台）。
- **限制**：
  - 仅支持本地插件，无远程插件或热更新。
  - 调度器仅支持串行执行，无并发优化。
  - 无 WebSocket 实时监控。
  - 无集群部署支持。
- **开发重点**：
  - 实现核心模块：`FlowManager`, `PluginManager`, `Scheduler`, `PythonCenter`。
  - 提供简单示例 DAG 和插件。
  - 确保沙箱安全性。

### 版本 0.2 - 大部分功能可用
- **目标**：扩展功能，优化性能，支持生产环境基本使用。
- **新增功能**：
  - 流程图管理：支持节点依赖分析和执行路径优化。
  - 插件管理：支持远程插件（`remote` 类型）和热更新。
  - 调度器：支持并行执行、任务队列管理和优先级调度。
  - 通信：添加 WebSocket 实时推送日志和状态。
  - AI 集成：支持多 AI 配置管理（OpenAI, Anthropic, Google）。
  - 数据存储：支持 Redis 和 PostgreSQL 数据存储接口。
  - 部署：支持 Docker 部署和基本集群配置（docker-compose）。
  - 监控：添加系统状态 API 和插件/流程图状态查询。
- **优化**：
  - 并发控制：限制最大并发任务和插件实例。
  - 缓存：启用 Redis 缓存支持。
  - 异常处理：增强错误恢复和重试机制。
- **限制**：
  - gRPC 和内存共享通信暂未实现。
  - 缺少高级负载均衡和资源分配。
  - 无跨语言插件支持。

### 版本 0.3 - 增强实现
- **目标**：提供生产级功能，支持复杂场景和高性能需求。
- **新增功能**：
  - 通信：实现 gRPC 协议和内存共享通信。
  - 插件管理：支持跨语言插件（Go, Java 等）通过 SDK 模板。
  - 调度器：高级负载均衡和动态资源分配。
  - AI 集成：支持 AI 辅助设计（如 DAG 优化建议）。
  - 持久化：支持配置和 DAG 的数据库存储（PostgreSQL/MongoDB）。
  - 监控：集成 Prometheus 和 Grafana 监控。
  - 安全性：增强沙箱隔离，支持多租户。
- **优化**：
  - 性能：优化异步并行执行，减少延迟。
  - 扩展性：支持大规模集群部署（Kubernetes）。
  - 开发者体验：完善 SDK 文档和测试套件。
- **重点**：
  - 跨语言兼容性和高可用性。
  - 提供详细贡献指南和 CI/CD 集成。

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    FlowData Core                            │
├─────────────────────────────────────────────────────────────┤
│  Flow Manager │  Plugin Manager │  Scheduler │  Runtime    │
├─────────────────────────────────────────────────────────────┤
│                    Context Layer                            │
│  Tool Registry │  AI Provider │  Data Store │  Logger     │
├─────────────────────────────────────────────────────────────┤
│                    Communication Layer                       │
│  WebSocket │  HTTP │  gRPC* │  MCP Protocol │ Socket     │
└─────────────────────────────────────────────────────────────┘
* gRPC 计划在 0.3 版本实现
```

## 核心组件

### 1. Flow Manager (流程图管理器)
- **功能**：
  - 解析和验证 YAML 格式的流程图定义。
  - 分析节点依赖关系，生成执行路径。
  - 管理流程图生命周期（注册、执行、销毁）。
- **实现**：使用 Pydantic 验证 DAG 模型，结合拓扑排序算法。

### 2. Plugin Manager (插件管理器)
- **功能**：
  - 自动发现和注册插件（支持 `local_package`, `local_standalone`, `remote`, `repo` 类型）。
  - 管理插件状态、依赖和热更新。
  - 提供插件实例化接口。
- **实现**：加载 JSON/YAML 元数据，结合 `PythonCenter` 或 `Communicator` 实例化。

### 3. Scheduler (调度器)
- **功能**：
  - 管理任务队列，支持优先级调度。
  - 控制并行和串行执行。
  - 实现资源分配和负载均衡。
- **实现**：使用 asyncio 和 Kahn 算法进行拓扑排序，动态调整执行顺序。

### 4. Runtime (运行时)
- **功能**：
  - 提供安全的 Python 沙箱环境。
  - 管理内存和 CPU 资源。
  - 处理执行异常和恢复。
- **实现**：使用 `RestrictedPython` 限制不安全操作，集成 `biezhi_sdk`。

### 5. Context Layer (上下文层)
- **功能**：
  - 管理工具注册表、AI 服务和数据存储。
  - 提供统一接口调用 AI 和存储工具。
  - 集成日志和监控。
- **实现**：基于 MCP 协议理念，抽象工具调用接口。

### 6. Communication Layer (通信层)
- **功能**：
  - 支持 HTTP（FastAPI）、WebSocket（实时日志/状态）和 TCP socket（本地插件）。
  - 计划支持 gRPC 和内存共享（0.3 版本）。
- **实现**：抽象 `Communicator` 类，适配多种协议。

## 安装和使用

### 作为 pip 包安装
```bash
pip install flowdata-core
```

### 依赖要求
```
fastapi==0.100.0
uvicorn==0.22.0
pydantic==2.0.0
asyncio==3.4.3
restrictedpython==5.2
requests==2.28.1
websockets==10.4
openai==0.27.0
numpy==1.24.0
pandas==1.5.0
pyyaml==6.0
```

### 基本使用
```python
from flowdata_core import FlowDataCore

# 初始化核心系统
core = FlowDataCore(
    config={
        "runtime": {"python_version": ">=3.8", "max_workers": 10, "memory_limit": "2GB"},
        "scheduler": {"queue_size": 1000, "max_concurrent": 5},
        "communication": {"websocket_port": 8080, "http_port": 8081}
    }
)

# 启动系统
await core.start()

# 注册流程图
with open("flow.yaml", "r") as f:
    flow_definition = yaml.safe_load(f)
flow_id = await core.register_flow(flow_definition)

# 执行流程图
result = await core.execute_flow(flow_id, {"collector": {"rss_urls": ["https://example.com/rss"]}})

# 停止系统
await core.stop()
```

## 配置说明

### 核心配置
```yaml
# config.yaml
core:
  runtime:
    python_version: ">=3.8"
    max_workers: 10
    memory_limit: "2GB"
    timeout: 300
  scheduler:
    queue_size: 1000
    max_concurrent: 5
    retry_attempts: 3
  communication:
    websocket_port: 8080
    http_port: 8081
    mcp_port: 8082
  tools:
    ai_providers:
      - name: "openai"
        api_key: "sk-xxx"
        model: "gpt-4"
      - name: "anthropic"
        api_key: "sk-xxx"
        model: "claude-3"
    data_stores:
      - redis
      - postgresql
      - mongodb
```

## 工具集成

### AI 工具集成
```python
from flowdata_core.context import get_context

async def process_data(data, config):
    context = get_context()
    
    # 调用 OpenAI
    response = await context.call_ai(
        provider="openai",
        model="gpt-4",
        prompt="分析以下数据...",
        data=data
    )
    
    return response
```

### 数据存储工具
```python
async def store_data(data, config):
    context = get_context()
    
    # 存储到 Redis
    await context.store_data(
        provider="redis",
        key="news:latest",
        data=data,
        ttl=3600
    )
    
    # 查询 PostgreSQL
    result = await context.query_data(
        provider="postgresql",
        query="SELECT * FROM news WHERE category = %s",
        params=["technology"]
    )
    
    return result
```

## MCP 协议集成

### 工具注册
```python
from flowdata_core.mcp import register_tool

@register_tool("custom_analyzer")
async def analyze_data(data: dict) -> dict:
    """自定义数据分析工具"""
    return {"analysis": "result"}
```

### 工具发现
```python
async def discover_tools():
    context = get_context()
    tools = await context.list_tools()
    for tool in tools:
        print(f"工具: {tool.name}, 描述: {tool.description}")
```

## 流程图管理

### 流程图定义
```yaml
# flow.yaml
flow:
  id: "news_processing"
  name: "新闻处理流程"
  version: "1.0.0"
  nodes:
    - id: "collector"
      plugin_name: "news_collector"
      config:
        source: "rss"
        url: "https://example.com/rss"
    - id: "translator"
      plugin_name: "news_translator"
      config:
        target_language: "en"
        ai_model: "gpt-4"
      inputs: ["collector.output"]
    - id: "analyzer"
      plugin_name: "sentiment_analyzer"
      config:
        model: "claude-3"
      inputs: ["translator.output"]
    - id: "storage"
      plugin_name: "data_storage"
      config:
        provider: "postgresql"
        table: "processed_news"
      inputs: ["analyzer.output"]
  outputs:
    - node: "storage"
      port: "result"
```

### 流程图注册和执行
```python
async def register_and_run():
    core = FlowDataCore()
    
    # 注册流程图
    with open("flow.yaml", "r") as f:
        flow_definition = yaml.safe_load(f)
    flow_id = await core.register_flow(flow_definition)
    
    # 执行流程图
    result = await core.execute_flow(flow_id, {
        "collector": {"rss_urls": ["https://example.com/rss"]}
    })
    print("执行结果:", result)
```

## 插件开发

### 插件接口
```python
from flowdata_core.plugin import Plugin, PluginConfig
from datetime import datetime

class NewsTranslatorPlugin(Plugin):
    def __init__(self, config: PluginConfig):
        super().__init__(config)
        self.name = "news_translator"
        self.version = "1.0.0"
    
    async def execute(self, inputs: dict, config: dict) -> dict:
        news_data = inputs.get("news_data", [])
        target_lang = config.get("target_language", "en")
        translated_data = await self._translate_news(news_data, target_lang)
        return {
            "translated_news": translated_data,
            "metadata": {
                "source_count": len(news_data),
                "target_language": target_lang,
                "timestamp": datetime.now().isoformat()
            }
        }
    
    async def _translate_news(self, news_data: list, target_lang: str) -> list:
        # 实现翻译逻辑
        pass
```

### 插件配置
```yaml
# plugin.yaml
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

## Python SDK (biezhi_sdk)
供插件开发使用，支持与 Core 的高效通信。
```python
from biezhi_sdk.core import SocketClient
import json

async def plugin_communication():
    client = SocketClient(host="localhost", port=12345)  # 端口由 Core 分配
    await client.connect()
    await client.send(json.dumps({"data": "input"}))
    result = await client.receive()
    return json.loads(result)
```

## 监控和日志

### 系统监控
```python
async def get_system_status():
    core = FlowDataCore()
    status = await core.get_status()
    print(f"系统状态: {status}")
    
    flows = await core.list_flows()
    for flow in flows:
        print(f"流程图: {flow.id}, 状态: {flow.status}")
    
    plugins = await core.list_plugins()
    for plugin in plugins:
        print(f"插件: {plugin.name}, 状态: {plugin.status}")
```

### 日志配置
```python
import logging
from flowdata_core.logging import setup_logging

setup_logging(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("flowdata.log"),
        logging.StreamHandler()
    ]
)
```

## API 暴露

### 核心端点
```python
from fastapi import FastAPI, WebSocket
from flowdata_core import FlowDataCore

app = FastAPI()
core = FlowDataCore()

@app.post("/plugins/add")
async def add_plugin(plugin_type: str, path_or_url: str):
    plugin = core.plugin_manager.load_plugin(plugin_type, path_or_url)
    return {"status": "added", "plugin": plugin.dict()}

@app.post("/dag/register")
async def register_dag(dag: dict):
    flow_id = await core.register_flow(dag)
    return {"status": "registered", "flow_id": flow_id}

@app.post("/dag/run/{flow_id}")
async def run_dag(flow_id: str):
    await core.execute_flow(flow_id)
    return {"status": "running"}

@app.websocket("/ws/{flow_id}")
async def websocket_endpoint(websocket: WebSocket, flow_id: str):
    await websocket.accept()
    queue = core.scheduler.status_queues.get(flow_id)
    while queue:
        msg = await queue.get()
        await websocket.send_json(msg)
```

### AI 配置管理
```python
@app.post("/ai/config/add")
async def add_ai_config(ai_config: dict):
    core.config.ai_configs[ai_config["name"]] = ai_config
    return {"status": "added"}

@app.post("/ai/config/select/{name}")
async def select_ai_config(name: str):
    if name in core.config.ai_configs:
        core.config.current_ai_config = name
        return {"status": "selected"}
    return {"error": "not found"}
```

## 部署和扩展

### Docker 部署
```dockerfile
# Dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8080 8081 8082
CMD ["python", "-m", "flowdata_core"]
```

### 集群部署
```yaml
# docker-compose.yml
version: '3.8'
services:
  flowdata-core:
    image: flowdata-core:latest
    ports:
      - "8080:8080"
      - "8081:8081"
      - "8082:8082"
    environment:
      - FLOWDATA_ENV=production
      - MAX_WORKERS=20
    volumes:
      - ./config:/app/config
      - ./data:/app/data
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
  postgresql:
    image: postgres:15
    environment:
      - POSTGRES_DB=flowdata
      - POSTGRES_USER=flowdata
      - POSTGRES_PASSWORD=password
    ports:
      - "5432:5432"
```

## 性能优化

### 并发控制
```python
core = FlowDataCore(
    max_workers=20,
    max_concurrent_flows=10,
    max_concurrent_plugins=50
)
```

### 缓存策略
```python
core = FlowDataCore(
    cache_enabled=True,
    cache_provider="redis",
    cache_ttl=3600
)
```

## 故障排除

### 常见问题
1. **插件加载失败**：检查元数据文件（`plugin.json/yaml`）、依赖安装和日志。
2. **流程图执行超时**：增加超时时间、优化节点逻辑或减少并发。
3. **内存不足**：降低并发数、启用流式处理或增加资源。

### 调试模式
```python
core = FlowDataCore(debug=True)
await core.set_log_level(logging.DEBUG)
```

## 项目目录结构
```
flowdata-core/
├── main.py              # 入口文件
├── config.py            # 配置管理
├── scheduler.py         # DAG 调度器
├── plugin_manager.py    # 插件管理
├── ai_integration.py    # AI 调用模块
├── communication.py     # 通信协议抽象
├── python_center.py     # Python 运行时
├── biezhi_sdk/          # Python SDK
├── models/              # 数据模型
├── api/                 # API 端点
├── utils/               # 工具函数
├── requirements.txt     # 依赖
├── config.yaml          # 默认配置
└── plugins/             # 本地插件目录
```

## 贡献指南
1. Fork 项目。
2. 创建功能分支（`git checkout -b feature/xxx`）。
3. 提交更改（`git commit -m "Add xxx feature"`）。
4. 推送分支（`git push origin feature/xxx`）。
5. 创建 Pull Request。

## 许可证
MIT License - 详见 LICENSE 文件

---

### 合并说明
1. **统一命名**：采用 `FlowData Core` 作为主要名称，保留 `Biezhi` 作为项目别名，确保一致性。
2. **补充细节**：
   - 从 `core.md` 引入详细的目录结构、数据模型（Pydantic）、通信协议实现和 SDK 细节。
   - 补充 AI 配置管理 API 和 WebSocket 实时推送功能。
   - 添加 `biezhi_sdk` 的具体实现和使用示例。
3. **查漏补缺**：
   - 确保所有模块（`FlowManager`, `PluginManager`, `Scheduler`, `Runtime` 等）功能描述完整。
   - 添加缺失的依赖（如 `pyyaml`）和配置示例。
   - 完善通信层的 socket 实现细节，明确 gRPC 为未来计划。
4. **版本规划**：
   - 定义 0.1（MVP）、0.2（功能完善）、0.3（增强）三个阶段，明确功能范围和优先级。
   - 确保版本规划与现有功能对齐，突出异步、并发和安全性。
5. **开发者友好**：
   - 结构化文档，添加清晰的代码示例和配置说明。
   - 提供故障排除和调试指南，方便开发者使用 Cursor 开发。

这个合并后的 `README.md` 提供了完整的项目描述、实现细节和开发路线图，适合作为后续开发的基础。