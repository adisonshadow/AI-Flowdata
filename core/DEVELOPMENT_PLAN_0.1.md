# FlowData Core 0.1 版本开发计划

## 概述
实现 FlowData Core 的最小可行产品（MVP），支持基本 DAG 执行和插件调用，提供 Python SDK 与 Core 的通信能力。

## 开发目标
- 实现核心功能：流程图管理、插件管理、调度器、运行时
- 支持本地 Python 插件加载和运行
- 提供基本的 DAG 执行能力
- 实现 Python SDK 与 Core 的通信
- 确保沙箱安全性

## 项目结构
```
core/
├── __init__.py
├── main.py                 # 主入口文件
├── config.py               # 配置管理
├── core.py                 # 核心系统类
├── flow_manager.py         # 流程图管理器
├── plugin_manager.py       # 插件管理器
├── scheduler.py            # DAG 调度器
├── runtime.py              # Python 运行时
├── communication.py        # 通信协议抽象
├── models/                 # 数据模型
│   ├── __init__.py
│   ├── flow.py            # 流程图模型
│   ├── plugin.py          # 插件模型
│   └── config.py          # 配置模型
├── api/                    # API 端点
│   ├── __init__.py
│   ├── routes.py          # 路由定义
│   └── websocket.py       # WebSocket 处理
├── utils/                  # 工具函数
│   ├── __init__.py
│   ├── logger.py          # 日志工具
│   └── security.py        # 安全工具
├── requirements.txt        # 依赖
├── config.yaml            # 默认配置
└── plugins/               # 本地插件目录
    └── examples/
        ├── news_collector/
        └── news_translator/
```

## 开发阶段

### 阶段 1: 基础架构 (2-3 天)
1. **创建项目结构**
   - 建立目录结构
   - 创建基础文件
   - 设置依赖管理

2. **实现配置管理**
   - 配置文件加载
   - 环境变量支持
   - 配置验证

3. **实现数据模型**
   - 流程图模型 (Pydantic)
   - 插件模型
   - 配置模型

### 阶段 2: 核心组件 (3-4 天)
1. **流程图管理器**
   - YAML 解析
   - DAG 验证
   - 依赖分析

2. **插件管理器**
   - 插件发现
   - 元数据加载
   - 实例化管理

3. **调度器**
   - 拓扑排序
   - 任务队列
   - 串行执行

4. **运行时**
   - Python 沙箱
   - 安全限制
   - 异常处理

### 阶段 3: 通信和 API (2-3 天)
1. **通信协议**
   - HTTP API (FastAPI)
   - TCP Socket
   - 协议抽象

2. **WebSocket 支持**
   - 实时状态推送
   - 日志流
   - 连接管理

3. **API 端点**
   - 流程图管理
   - 插件管理
   - 执行控制

### 阶段 4: SDK 和集成 (2-3 天)
1. **Python SDK**
   - Socket 客户端
   - 通信接口
   - 错误处理

2. **示例插件**
   - 新闻收集器
   - 新闻翻译器
   - 测试用例

3. **集成测试**
   - 端到端测试
   - 性能测试
   - 安全测试

## 技术实现细节

### 1. 流程图管理器
- 使用 Pydantic 验证 DAG 结构
- 实现 Kahn 算法进行拓扑排序
- 支持节点依赖验证

### 2. 插件管理器
- 支持 `local_package` 类型插件
- JSON/YAML 元数据解析
- 动态插件加载

### 3. 调度器
- 基于 asyncio 的异步执行
- 任务状态管理
- 错误恢复机制

### 4. 运行时
- 使用 `RestrictedPython` 限制操作
- 内存和 CPU 资源控制
- 执行超时管理

### 5. 通信协议
- FastAPI 提供 HTTP API
- TCP Socket 支持本地插件
- WebSocket 实时状态推送

## 依赖管理
```
fastapi==0.100.0
uvicorn==0.22.0
pydantic==2.0.0
asyncio==3.4.3
restrictedpython==5.2
requests==2.28.1
websockets==10.4
pyyaml==6.0
python-multipart==0.0.6
```

## 测试策略
1. **单元测试**: 每个核心组件
2. **集成测试**: 端到端流程
3. **性能测试**: 并发和负载
4. **安全测试**: 沙箱隔离

## 部署配置
1. **开发环境**: 本地运行
2. **Docker**: 容器化部署
3. **配置管理**: 环境变量 + 配置文件

## 风险评估
1. **技术风险**: 沙箱安全性、异步并发
2. **时间风险**: 功能复杂度、测试覆盖
3. **质量风险**: 代码质量、文档完整性

## 成功标准
1. 能够加载和执行基本 DAG
2. 支持本地插件运行
3. SDK 与 Core 正常通信
4. 通过基本安全测试
5. 提供完整 API 文档

## 后续规划
- 0.2 版本：并行执行、远程插件、热更新
- 0.3 版本：gRPC、跨语言插件、集群部署
