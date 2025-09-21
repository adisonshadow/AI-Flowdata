# FlowData Core 0.1 版本使用说明

## 概述

FlowData Core 0.1 版本是 MVP（最小可行产品）实现，提供了基本的 DAG 流程图执行和插件调用功能。本版本支持本地 Python 插件、基本的流程图管理、安全的代码执行环境，以及 Python SDK 与 Core 的通信。

## 功能特性

- ✅ **流程图管理**：支持 YAML 格式的 DAG 定义、解析和执行
- ✅ **插件系统**：支持本地 Python 插件（`local_package` 类型）
- ✅ **调度器**：基本的拓扑排序和串行执行
- ✅ **运行时**：内置 Python 沙箱，限制不安全操作
- ✅ **通信协议**：支持 TCP Socket 通信
- ✅ **Python SDK**：提供客户端接口与 Core 通信
- ✅ **安全沙箱**：限制文件操作、代码执行等危险操作

## 安装和运行

### 1. 安装依赖

```bash
cd core
pip install -r requirements.txt
```

### 2. 启动 Core 服务

```bash
# 使用默认配置启动
python -m core.main

# 使用自定义配置文件启动
python -m core.main --config /path/to/config.yaml
```

### 3. 运行测试

```bash
# 运行完整测试
python test_core.py
```

## 配置说明

### 默认配置

系统使用 `config.yaml` 作为默认配置文件，主要配置项包括：

```yaml
core:
  runtime:
    python_version: ">=3.8"
    max_workers: 10
    memory_limit: "2GB"
    timeout: 300
    sandbox_enabled: true
  
  scheduler:
    queue_size: 1000
    max_concurrent: 1  # 0.1版本仅支持串行执行
    retry_attempts: 3
  
  communication:
    http_port: 8080
    websocket_port: 8081
    socket_port: 8082  # SDK通信端口
    host: "0.0.0.0"
  
  security:
    max_execution_time: 300
    allowed_modules: ["json", "datetime", "math", "re", "collections"]
    blocked_functions: ["open", "exec", "eval", "compile", "input"]
  
  plugins:
    local_path: "./plugins"
    auto_discover: true
    max_instances: 50
```

### 环境变量配置

支持通过环境变量覆盖配置：

```bash
export FLOWDATA_MAX_WORKERS=20
export FLOWDATA_MEMORY_LIMIT=4GB
export FLOWDATA_SOCKET_PORT=8083
export FLOWDATA_LOG_LEVEL=DEBUG
```

## 使用示例

### 1. 基本使用

```python
import asyncio
from core import FlowDataCore

async def main():
    # 创建核心系统
    core = FlowDataCore()
    
    # 启动系统
    await core.start()
    
    # 注册流程图
    flow_definition = {
        "config": {
            "name": "测试流程",
            "description": "简单的测试流程"
        },
        "nodes": [
            {
                "id": "test_node",
                "name": "测试节点",
                "plugin_name": "news_collector",
                "config": {"rss_urls": ["https://example.com/rss"]}
            }
        ]
    }
    
    flow_id = await core.register_flow(flow_definition)
    print(f"流程图注册成功: {flow_id}")
    
    # 执行流程图
    execution_id = await core.execute_flow(flow_id)
    print(f"执行开始: {execution_id}")
    
    # 停止系统
    await core.stop()

# 运行
asyncio.run(main())
```

### 2. 使用 SDK 客户端

```python
import asyncio
from biezhi_sdk import FlowDataClient

async def main():
    # 创建客户端
    client = FlowDataClient()
    await client.connect()
    
    # 获取系统状态
    status = await client.get_system_status()
    print(f"系统状态: {status}")
    
    # 注册流程图
    flow_id = await client.register_flow(flow_definition)
    
    # 执行流程图
    execution_id = await client.execute_flow(flow_id)
    
    # 断开连接
    await client.disconnect()

# 运行
asyncio.run(main())
```

### 3. 插件开发

#### 插件目录结构

```
plugins/
└── examples/
    ├── news_collector/
    │   ├── plugin.yaml      # 插件元数据
    │   └── main.py          # 插件主文件
    └── news_translator/
        ├── plugin.yaml
        └── main.py
```

#### 插件元数据 (plugin.yaml)

```yaml
plugin:
  name: "my_plugin"
  version: "1.0.0"
  description: "我的插件描述"
  type: "local_package"
  category: "processor"
  
  inputs:
    - name: "input_data"
      type: "dict"
      required: true
  
  outputs:
    - name: "output_data"
      type: "dict"
  
  config:
    - name: "param1"
      type: "string"
      default: "default_value"
  
  entry_point: "main.py"
```

#### 插件实现 (main.py)

```python
class MyPlugin:
    def __init__(self, config):
        self.config = config
    
    def execute(self, inputs, config):
        # 处理输入数据
        input_data = inputs.get('input_data', {})
        
        # 执行业务逻辑
        result = self._process_data(input_data)
        
        # 返回结果
        return {
            'output_data': result,
            'metadata': {
                'processed_at': datetime.now().isoformat()
            }
        }
    
    def _process_data(self, data):
        # 实现具体的数据处理逻辑
        return data
```

### 4. 流程图定义

#### 基本流程图

```yaml
flow:
  id: "news_processing"
  name: "新闻处理流程"
  description: "收集新闻并翻译"
  
  nodes:
    - id: "collector"
      name: "新闻收集器"
      plugin_name: "news_collector"
      config:
        rss_urls: ["https://example.com/rss"]
        max_items: 10
      inputs: []
    
    - id: "translator"
      name: "新闻翻译器"
      plugin_name: "news_translator"
      config:
        target_language: "en"
      inputs: ["collector.news_data"]
  
  outputs:
    - node: "translator"
      port: "translated_news"
```

## API 接口

### 核心系统接口

- `FlowDataCore.start()` - 启动系统
- `FlowDataCore.stop()` - 停止系统
- `FlowDataCore.register_flow(flow_definition)` - 注册流程图
- `FlowDataCore.execute_flow(flow_id, inputs)` - 执行流程图
- `FlowDataCore.get_system_status()` - 获取系统状态

### SDK 客户端接口

- `FlowDataClient.connect()` - 连接服务器
- `FlowDataClient.disconnect()` - 断开连接
- `FlowDataClient.register_flow(flow_definition)` - 注册流程图
- `FlowDataClient.execute_flow(flow_id, inputs)` - 执行流程图
- `FlowDataClient.get_status(status_type)` - 获取状态信息

## 安全特性

### 沙箱环境

- 限制文件操作（`open`, `file` 等）
- 禁止动态代码执行（`exec`, `eval` 等）
- 限制模块导入（白名单机制）
- 执行时间限制

### 安全配置

```yaml
security:
  max_execution_time: 300
  allowed_modules: ["json", "datetime", "math", "re", "collections"]
  blocked_functions: ["open", "exec", "eval", "compile", "input"]
```

## 监控和日志

### 日志配置

```yaml
logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: "flowdata.log"
  console: true
```

### 状态监控

- 系统运行状态
- 流程图执行状态
- 插件加载状态
- 任务执行统计

## 故障排除

### 常见问题

1. **插件加载失败**
   - 检查插件元数据文件格式
   - 确认插件依赖已安装
   - 查看日志文件中的错误信息

2. **流程图执行失败**
   - 验证 DAG 结构（无循环依赖）
   - 检查节点配置和插件名称
   - 确认输入数据格式正确

3. **连接失败**
   - 检查端口是否被占用
   - 确认防火墙设置
   - 验证网络连接

### 调试模式

```bash
export FLOWDATA_LOG_LEVEL=DEBUG
python -m core.main
```

## 性能说明

### 0.1 版本限制

- 仅支持串行执行（`max_concurrent: 1`）
- 无并行优化
- 基本的任务队列管理
- 简单的资源控制

### 性能优化建议

- 合理设置超时时间
- 优化插件代码逻辑
- 减少不必要的数据传输
- 使用适当的内存限制

## 后续版本规划

### 0.2 版本（计划中）

- 并行执行支持
- 远程插件支持
- 热更新机制
- WebSocket 实时监控

### 0.3 版本（计划中）

- gRPC 协议支持
- 跨语言插件
- 集群部署
- 高级负载均衡

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 创建 Pull Request

## 许可证

MIT License

---

**注意**：这是 0.1 MVP 版本，功能相对简单，主要用于验证核心概念和基本功能。生产环境使用请等待后续版本。
