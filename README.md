# 项目介绍

Biezhi 是一个开源项目，旨在提供一个结合人工智能（AI）的、可视化数据计算、分析与报告平台。项目灵感来源于 ComfyUI，使用有向无环图 (DAG) 的方式来设计和运行数据流程。用户可以通过拖拽式界面构建复杂的计算管道，支持数据处理、AI 模型集成、分析任务和报告生成。

## ✨ 核心特性

- 🎯 **可视化工作流设计** - DAG 流程图：可视化设计数据流，支持节点（算子）连接、参数配置和实时测试。
- 🤖 **AI 辅助设计** - 无缝集成 AI 模型，分两部分作用：一是作为算子调用（如在节点中直接使用 AI 进行数据处理或分析）；二是帮助用户设计流程图（如 AI 辅助生成或优化 DAG 结构、建议节点连接）。
- 📦 **插件化架构** - 高度可扩展，支持多种插件添加方式，不限于特定编程语言。
- 🔄 **跨平台** - UI 基于 Web 技术，核心基于 Python，支持本地和远程部署。
- 🐍 **内置 Python 引擎** - 免安装直接执行 Python 脚本
- 📤 **导入导出** - 支持 YAML 格式的项目导入导出
- 🚀 **测试部署** - 支持工作流测试和部署到生产环境
- 💾 **开源与社区驱动** - 鼓励开发者贡献自定义算子插件，推动生态发展


## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                     Biezhi Web                              │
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

项目分为三个主要组件，形成一个完整的端到端系统：
### 一、Biezhi Web

- 功能：用户界面层，负责项目管理、DAG 流程图设计、测试、部署和 AI 模型配置。
- 技术：基于 Node.js 和 React 构建，使用 React Flow 实现拖拽式 DAG 编辑。
- 存储：所有流程图设计、项目配置存储在浏览器的 localStorage 中，便于快速迭代和离线使用。
- 关键特性：

  - 项目管理：创建、导入、导出计算项目。
  - 流程图设计：添加节点（算子）、连接边、配置输入/输出；支持 AI 辅助设计（如 AI 建议节点、自动优化流程）。
  - 测试与部署：实时运行 DAG，监控节点状态，部署到生产环境。
  - AI 配置：集成 AI 模型（如 OpenAI API 或本地模型），作为算子或设计助手。
  - 插件加载：从本地或远程加载自定义算子插件。


与 Core 交互：通过 API 调用 Biezhi Core，实现流程图的注册、执行和状态监控。

### 二、Biezhi Core

- 功能：核心引擎，负责将 UI 设计的流程图转换为可执行的内存实例，实现数据流的调度和管理。
- 技术：纯 Python 实现，支持插件注册、实例化和调度。
- 关键特性：

  - 插件注册与实例化：加载流程图关联的插件到内存，支持自动/手动实例化。
  - 数据调度：推送数据到插件节点，收集计算结果，监控状态（异常、空闲、计算中、繁忙、拥堵）。
  - AI 调用：根据插件需求，调用外部 AI 服务并返回结果；同时支持 AI 辅助 DAG 设计的功能集成。
  - API 暴露：

新插件添加 API：用于动态加载插件。
已安装插件 API：查询插件列表、元数据和状态。


通信：与插件使用本项目自定义的公开标准协议（基于 HTTP、Socket、gRPC 等），参考 MCP 的异构优点，确保多语言支持。


运行模式：作为独立服务运行，与 UI 通过 HTTP/WebSocket 通信。

### 三、Biezhi Python 计算中心

- 功能：内置的本地 Python 计算环境，专用于运行本地算子插件。
- 技术：基于 Python 的沙箱环境（如使用 restrictedpython 或虚拟环境）。
- 关键特性：

  - 依赖管理：插件注册时自动检查依赖，如果缺失则安装（使用 pip 在沙箱内）。
  - 沙箱运行：插件代码在隔离环境中执行，防止安全风险。
  - 限制：仅支持 Python 插件，集成到 Core 的调度中。


与 Core 集成：Core 将 Python 插件任务委托给计算中心执行，并为本地算子插件包自动处理通信（无需插件自行定义）。

### 四、插件系统
插件是 Biezhi 的核心扩展机制，支持四种添加方式。每个插件需定义完整的元数据文件（类似 npm package.json），支持 JSON 或 YAML 格式。

#### 元数据定义

插件的元数据文件（例如 biezhi.json 或 biezhi.yaml）必须包括：

- 基本信息：name, version, description, author。
- 模式 (Schema)：输入/输出端口定义（类型、默认值，参考ORM的模型定义）。
- 依赖 (Dependencies)：所需库或环境（Python 插件自动安装）。
- 通讯协议：仅针对本地独立/远程插件，定义为本项目自定义标准（基于 HTTP/Socket/gRPC）；本地算子插件包无需此项，通信由 Core 自动处理。
- 配置：常量参数。

#### 插件添加方式

1. 本地算子插件包 (Local Operator Plugin Package)：

  - 模式：自动实例化。
  - 限制：仅 Python，使用内置 Python 计算中心。
  - 通信：由 Core 自动完成，无需插件定义。
  - 添加步骤：将插件包（包含元数据和代码）放置到指定目录，Core 自动加载。


2. 本地独立算子应用 (Local Standalone Operator)：

  - 模式：手动实例化。
  - 限制：不限语言，插件自行计算。
  - 通信：使用自定义协议（基于 HTTP/Socket/gRPC）。
  - 添加步骤：运行本地应用，Core 通过协议连接。


3. 远程算子应用 (Remote Operator Application)：

  - 模式：手动实例化。
  - 限制：不限语言，支持分布式部署。
  - 通信：使用自定义协议（基于 HTTP/Socket/gRPC）。
  - 添加步骤：提供远程 URL，Core 通过网络协议连接。


4. 插件库下载 (Plugin Repository)：

  - 模式：混合（自动/手动）。
  - 添加步骤：从官方/社区仓库下载，集成到本地。


插件通信统一使用自定义协议（参考 MCP 异构优点），确保 Core 可以推送数据、获取结果和状态。


## 🚀 快速开始

### 环境要求

- Node.js 18+
- npm 或 yarn
- 现代浏览器 (Chrome 90+, Firefox 88+, Safari 14+, Edge 90+)

### 安装和运行

1. **克隆项目**
```bash
git clone https://github.com/yourusername/flowdata.git
cd flowdata
```

2. **安装依赖**
```bash
npm install
# 或
yarn install
```

3. **启动开发服务器**
```bash
npm run dev
# 或
yarn dev
```

4. **打开浏览器**
访问 [http://localhost:5173](http://localhost:5173)

### 构建生产版本

```bash
npm run build
# 或
yarn build
```

## 📚 使用指南

### 创建第一个项目

1. 点击 "新建项目" 按钮
2. 输入项目名称和描述
3. 在流程图画布中拖拽节点
4. 连接节点创建数据流
5. 配置节点参数
6. 保存项目

### 使用 AI 辅助设计

1. 在设置中配置 AI 模型和 API Key
2. 选择适合的 AI 模型 (OpenAI, Claude, Gemini 等)
3. 点击 AI 助手按钮
4. 描述你的数据分析需求
5. AI 将自动生成工作流
6. 根据需要调整和优化

### 配置 AI 模型

1. 进入 AI 配置页面
2. 选择 AI 服务提供商
3. 输入 API Key 和配置参数
4. 测试连接是否正常
5. 保存配置并设为默认模型

### 安装和使用插件

1. 打开插件市场
2. 搜索需要的插件
3. 点击安装
4. 在节点库中找到并使用

## 🤖 AI 模型支持

### 内置 AI 包
- **OpenAI** - GPT-4, GPT-3.5-turbo, DALL-E 3
- **Anthropic** - Claude 3.5 Sonnet, Claude 3 Haiku
- **Google** - Gemini Pro, Gemini Flash
- **本地模型** - Ollama, LM Studio, 自定义模型
- **开源模型** - Llama, Mistral, CodeLlama

### AI 配置功能
- 多模型管理和切换
- API Key 安全存储
- 模型参数调优
- 成本监控和限制
- 本地模型集成

## 🔌 插件开发

```typescript
import { BasePlugin } from '@/plugins/interfaces/BasePlugin'

export class MyCustomPlugin extends BasePlugin {
  id = 'my-custom-plugin'
  name = 'My Custom Plugin'
  description = 'A custom data processing plugin'
  category = 'processor'
  
  async execute(inputs: any[], config: any): Promise<any> {
    // 实现插件逻辑
    return processedData
  }
  
  getConfigUI() {
    return {
      type: 'form',
      fields: [
        { name: 'param1', type: 'string', label: 'Parameter 1' }
      ]
    }
  }
}
```

### 插件接口规范

- `execute()` - 执行插件逻辑
- `validate()` - 验证输入参数
- `getConfigUI()` - 获取配置界面
- `getPreviewUI()` - 获取预览界面

## 🧪 测试

### 运行测试

```bash
# 单元测试
npm run test:unit

# 集成测试
npm run test:integration

# E2E 测试
npm run test:e2e

# 所有测试
npm run test
```

### 测试覆盖率

```bash
npm run test:coverage
```

## 📖 文档

- [项目设计文档](./FlowData_Project_Design.md)
- [开发计划](./Development_Plan.md)
- [项目结构说明](./Project_Structure.md)
- [用户手册](./docs/user/)
- [开发者文档](./docs/developer/)
- [API 文档](./docs/api/)

## 🤝 贡献指南

我们欢迎所有形式的贡献！

### 贡献方式

1. **报告 Bug** - 在 Issues 中报告问题
2. **功能建议** - 在 Discussions 中讨论新功能
3. **代码贡献** - 提交 Pull Request
4. **文档改进** - 帮助完善文档
5. **插件开发** - 开发新的插件

### 开发流程

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [ComfyUI](https://github.com/comfyanonymous/ComfyUI) - 灵感来源
- [React](https://reactjs.org/) - 前端框架
- [React Flow](https://reactflow.dev/) - 流程图组件
- [Chakra UI](https://chakra-ui.com/) - UI 组件库

## 📞 联系我们

- 项目主页: [https://github.com/yourusername/flowdata](https://github.com/yourusername/flowdata)
- 问题反馈: [Issues](https://github.com/yourusername/flowdata/issues)
- 功能讨论: [Discussions](https://github.com/yourusername/flowdata/discussions)
- 邮箱: your.email@example.com

## 🗺️ 路线图

### v1.0.0 (当前版本)
- [x] 基础项目管理
- [x] 流程图编辑器
- [x] 基础节点系统
- [x] 本地数据存储

### v1.1.0 (计划中)
- [ ] AI 辅助设计
- [ ] 插件市场
- [ ] 执行引擎
- [ ] 测试功能

### v1.2.0 (计划中)
- [ ] 云端存储
- [ ] 团队协作
- [ ] 移动端适配
- [ ] 性能优化

---

⭐ 如果这个项目对你有帮助，请给我们一个 Star！
