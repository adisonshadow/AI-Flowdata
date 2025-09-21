# FlowData - 基于 Graph/Nodes 的数据分析平台

## 项目概述

FlowData 是一个基于 Web 的数据分析平台，采用类似 ComfyUI 的 graph/nodes/flowchart 界面设计。用户可以通过拖拽节点、连接数据流的方式构建数据分析工作流。

### 核心特性
- 🎯 可视化工作流设计
- 🤖 AI 辅助设计
- 📦 插件化架构
- 💾 本地存储
- 📤 导入导出
- 🚀 测试部署

## 系统架构

### 整体架构
```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React.js)                      │
├─────────────────────────────────────────────────────────────┤
│  Project Manager │  Flowchart Editor │  Plugin Manager      │
├─────────────────────────────────────────────────────────────┤
│                    Core Engine                               │
│  Node Executor │  Data Flow │  Plugin Loader │  AI Assistant │
├─────────────────────────────────────────────────────────────┤
│                    Scheduler Center                          │
│  Task Queue │  Status Monitor │  Data Router │  Load Balancer │
├─────────────────────────────────────────────────────────────┤
│                    Python Engine                             │
│  Runtime │  Script Executor │  Dependency Manager │  Sandbox │
├─────────────────────────────────────────────────────────────┤
│                    Data Layer                               │
│  LocalStorage │  IndexedDB │  File System │  External APIs  │
└─────────────────────────────────────────────────────────────┘
```

### 技术栈
- 前端: React 18 + TypeScript + Vite
- UI: Chakra UI + Tailwind CSS
- 流程图: React Flow
- 状态管理: Zustand
- 后端: Node.js + Express + WebSocket
- Python: Pyodide (浏览器) / Python Runtime (服务器)
- 存储: LocalStorage + IndexedDB + Redis (可选)
- 通信: WebSocket + HTTP/2

## 功能模块

### 1. 项目管理模块
- 项目 CRUD 操作
- YAML 导入导出
- 项目设置和配置

### 2. 流程图编辑器
- 节点拖拽和连接
- 参数配置面板
- 工作流验证

### 3. 插件管理系统
- 插件库管理
- AI 插件推荐
- 插件安装更新

### 4. AI 辅助系统
- AI 模型配置和管理界面
- 内置常见 AI 包 (OpenAI, Claude, Gemini, 本地模型等)
- 工作流自动生成
- 插件智能推荐
- 测试数据生成
- API Key 和配置管理

### 5. 执行引擎
- 节点执行调度
- 数据流管理
- 状态监控

### 6. 调度中心 (Scheduler Center)
- 节点插件运行登记
- 状态变更通知
- 数据处理结果分发
- WebSocket 和 HTTP 双协议支持
- 任务队列管理
- 负载均衡

### 7. Python 处理引擎
- 内置 Python 运行时
- 免安装 Python 脚本执行
- 脚本热更新
- 依赖管理
- 安全沙箱

## 开发计划

### Phase 1: 基础框架 (2-3 周)
- 项目初始化和架构搭建
- 基础组件和路由

### Phase 2: 核心功能 (3-4 周)
- 项目管理和流程图编辑
- 节点系统和插件框架

### Phase 3: 高级功能 (3-4 周)
- AI 辅助和执行引擎
- 测试和部署功能

### Phase 4: 优化扩展 (2-3 周)
- 性能优化和用户体验
- 文档和部署

## 节点类型

- **采集节点**: 无输入，有输出
- **处理节点**: 有输入，有输出  
- **计算节点**: 有输入，有输出
- **存储节点**: 有输入，无输出
- **报告节点**: 有输入，无输出
