# FlowData 项目结构

## 目录结构概览

```
flowdata/
├── public/                 # 静态资源
├── src/                    # 源代码
│   ├── assets/            # 资源文件
│   ├── components/        # 组件
│   ├── hooks/             # 自定义 Hooks
│   ├── config/            # 配置文件
│   ├── layouts/           # 布局组件
│   ├── pages/             # 页面组件
│   ├── plugins/           # 插件系统
│   ├── router/            # 路由配置
│   ├── stores/            # 状态管理
│   ├── types/             # 类型定义
│   ├── utils/             # 工具函数
│   ├── scheduler/         # 调度中心
│   ├── python-engine/     # Python 处理引擎
│   └── main.tsx           # 应用入口
├── tests/                  # 测试文件
├── docs/                   # 文档
├── server/                 # 服务器端代码
│   ├── api/               # API 路由
│   ├── middleware/        # 中间件
│   ├── services/          # 业务逻辑
│   ├── scheduler/         # 调度中心服务
│   ├── python-runtime/    # Python 运行时
│   └── utils/             # 工具函数
├── shared/                 # 共享代码
│   ├── types/             # 共享类型定义
│   └── constants/         # 共享常量
├── scripts/                # 构建脚本
├── .env.example           # 环境变量示例
├── .eslintrc.js           # ESLint 配置
├── .prettierrc            # Prettier 配置
├── index.html             # HTML 模板
├── package.json            # 依赖配置
├── tsconfig.json          # TypeScript 配置
├── vite.config.ts         # Vite 配置
└── tailwind.config.js     # Tailwind 配置
```

## 详细目录说明

### `/src` - 源代码目录

#### `/src/assets/` - 资源文件
```
assets/
├── images/                # 图片资源
│   ├── icons/            # 图标文件
│   ├── logos/            # Logo 文件
│   └── backgrounds/      # 背景图片
├── styles/               # 样式文件
│   ├── main.css          # 主样式文件
│   ├── variables.css     # CSS 变量
│   └── components.css    # 组件样式
└── fonts/                # 字体文件
```

#### `/src/components/` - 组件目录
```
components/
├── common/               # 通用组件
│   ├── Button/          # 按钮组件
│   ├── Input/           # 输入组件
│   ├── Modal/           # 模态框组件
│   ├── Tooltip/         # 提示组件
│   └── Loading/         # 加载组件
├── flowchart/            # 流程图相关组件
│   ├── FlowchartCanvas/  # 流程图画布
│   ├── Node/            # 节点组件
│   ├── Edge/            # 边组件
│   ├── Port/            # 端口组件
│   └── Toolbar/         # 工具栏
├── project/              # 项目管理组件
│   ├── ProjectList/     # 项目列表
│   ├── ProjectForm/     # 项目表单
│   ├── ProjectCard/     # 项目卡片
│   └── ProjectSettings/ # 项目设置
├── plugin/               # 插件管理组件
│   ├── PluginLibrary/   # 插件库
│   ├── PluginCard/      # 插件卡片
│   ├── PluginConfig/    # 插件配置
│   └── PluginMarket/    # 插件市场
├── ai/                   # AI 辅助组件
    ├── AIConfig/        # AI 配置管理
    ├── ModelSelector/   # 模型选择器
    ├── AIChat/          # AI 对话
    ├── WorkflowGenerator/ # 工作流生成器
    ├── PluginRecommender/ # 插件推荐器
    └── AIPackageManager/ # AI 包管理器
├── scheduler/            # 调度中心组件
    ├── TaskQueue/        # 任务队列管理
    ├── StatusMonitor/    # 状态监控
    ├── DataRouter/       # 数据路由
    └── LoadBalancer/     # 负载均衡
├── python-engine/        # Python 引擎组件
    ├── ScriptEditor/     # 脚本编辑器
    ├── RuntimeManager/   # 运行时管理
    ├── DependencyManager/ # 依赖管理
    └── SandboxMonitor/   # 沙箱监控
```

#### `/src/hooks/` - 自定义 Hooks
```
hooks/
├── useProject.ts         # 项目管理逻辑
├── useFlowchart.ts       # 流程图逻辑
├── useNode.ts            # 节点逻辑
├── usePlugin.ts          # 插件管理逻辑
├── useAI.ts              # AI 功能逻辑
├── useAIConfig.ts        # AI 配置管理
├── useAIModels.ts        # AI 模型管理
├── useStorage.ts         # 存储逻辑
├── useTheme.ts           # 主题管理
├── useLocalStorage.ts    # 本地存储
├── useScheduler.ts       # 调度中心逻辑
├── usePythonEngine.ts    # Python 引擎逻辑
└── useWebSocket.ts       # WebSocket 通信
```

#### `/src/config/` - 配置文件
```
config/
├── constants.ts          # 常量定义
├── settings.ts           # 应用设置
├── api.ts               # API 配置
├── theme.ts             # 主题配置
└── plugins.ts           # 插件配置
```

#### `/src/layouts/` - 布局组件
```
layouts/
├── DefaultLayout.tsx     # 默认布局
├── ProjectLayout.tsx     # 项目编辑布局
└── AuthLayout.tsx        # 认证布局
```

#### `/src/pages/` - 页面组件
```
pages/
├── Home.tsx              # 首页
├── Projects.tsx          # 项目列表页
├── ProjectEdit.tsx       # 项目编辑页
├── PluginMarket.tsx      # 插件市场页
├── Settings.tsx          # 设置页
└── Help.tsx              # 帮助页
```

#### `/src/plugins/` - 插件系统
```
plugins/
├── core/                 # 核心插件
│   ├── Collector/        # 数据采集插件
│   ├── Processor/        # 数据处理插件
│   ├── Calculator/       # 数据计算插件
│   ├── Storage/          # 数据存储插件
│   └── Reporter/         # 报告生成插件
├── builtin/              # 内置插件
│   ├── CSVReader/        # CSV 读取器
│   ├── JSONParser/       # JSON 解析器
│   ├── DataFilter/       # 数据过滤器
│   ├── ChartGenerator/   # 图表生成器
│   └── ExcelExporter/    # Excel 导出器
├── external/             # 外部插件
└── interfaces/           # 插件接口定义
    ├── BasePlugin.ts     # 插件基类
    ├── PluginTypes.ts    # 插件类型
    └── PluginManager.ts  # 插件管理器
```

#### `/src/router/` - 路由配置
```
router/
├── index.ts              # 路由主文件
├── routes.ts             # 路由定义
└── guards.ts             # 路由守卫
```

#### `/src/stores/` - 状态管理
```
stores/
├── project.ts            # 项目状态
├── flowchart.ts          # 流程图状态
├── plugin.ts             # 插件状态
├── ui.ts                 # UI 状态
├── user.ts               # 用户状态
└── index.ts              # 状态管理入口
```

#### `/src/types/` - 类型定义
```
types/
├── project.ts            # 项目相关类型
├── flowchart.ts          # 流程图相关类型
├── node.ts               # 节点相关类型
├── plugin.ts             # 插件相关类型
├── ai.ts                 # AI 相关类型
├── ai-config.ts          # AI 配置相关类型
├── ai-models.ts          # AI 模型相关类型
├── scheduler.ts          # 调度中心相关类型
├── python.ts             # Python 引擎相关类型
├── websocket.ts          # WebSocket 相关类型
├── common.ts             # 通用类型
└── index.ts              # 类型导出
```

#### `/src/utils/` - 工具函数
```
utils/
├── storage.ts            # 存储工具
├── validation.ts         # 验证工具
├── format.ts             # 格式化工具
├── math.ts               # 数学工具
├── file.ts               # 文件工具
├── yaml.ts               # YAML 工具
├── ai.ts                 # AI 工具
├── ai-config.ts          # AI 配置工具
├── ai-models.ts          # AI 模型工具
├── websocket.ts          # WebSocket 工具
├── python.ts             # Python 执行工具
└── scheduler.ts          # 调度中心工具
```

### `/tests` - 测试目录
```
tests/
├── unit/                 # 单元测试
│   ├── components/       # 组件测试
│   ├── composables/      # 组合式函数测试
│   ├── utils/            # 工具函数测试
│   └── stores/           # 状态管理测试
├── integration/          # 集成测试
├── e2e/                  # 端到端测试
└── fixtures/             # 测试数据
```

### `/docs` - 文档目录
```
docs/
├── user/                 # 用户文档
├── developer/            # 开发者文档
├── api/                  # API 文档
├── examples/             # 示例文档
└── guides/               # 使用指南
```

### `/scripts` - 构建脚本
```
scripts/
├── build.js              # 构建脚本
├── deploy.js             # 部署脚本
├── test.js               # 测试脚本
└── generate.js           # 代码生成脚本
```

## 文件命名规范

### 组件文件
- 使用 PascalCase 命名
- 组件目录包含组件文件和样式文件
- 示例: `Button/Button.tsx`, `Button/Button.css`

### 工具文件
- 使用 camelCase 命名
- 功能相关的工具放在同一文件中
- 示例: `storage.ts`, `validation.ts`

### 类型文件
- 使用 camelCase 命名
- 按功能模块组织类型定义
- 示例: `project.ts`, `flowchart.ts`

### 配置文件
- 使用 kebab-case 命名
- 配置文件放在根目录或 config 目录
- 示例: `vite.config.ts`, `tailwind.config.js`

## 导入导出规范

### 组件导入
```typescript
// 使用具名导入
import { Button } from '@/components/common/Button'
import { ProjectList } from '@/components/project/ProjectList'
```

### 类型导入
```typescript
// 从类型文件导入
import type { Project, Flowchart } from '@/types'
import type { BasePlugin } from '@/plugins/interfaces/BasePlugin'
```

### 工具函数导入
```typescript
// 从工具文件导入
import { formatDate, validateEmail } from '@/utils'
import { saveToStorage, loadFromStorage } from '@/utils/storage'
```

### 自定义 Hooks 导入
```typescript
// 从自定义 Hooks 文件导入
import { useProject } from '@/hooks/useProject'
import { useFlowchart } from '@/hooks/useFlowchart'
```

## 模块化原则

### 单一职责
- 每个文件只负责一个功能模块
- 组件职责明确，避免功能混杂
- 工具函数功能单一，易于测试

### 高内聚低耦合
- 相关功能放在同一模块中
- 模块间依赖关系清晰
- 使用接口定义模块间的交互

### 可扩展性
- 插件系统支持动态加载
- 组件支持配置化定制
- 类型系统支持扩展

## 开发工作流

### 新功能开发
1. 在相应目录创建文件
2. 遵循命名规范
3. 添加类型定义
4. 编写测试用例
5. 更新文档

### 重构优化
1. 保持向后兼容
2. 更新相关测试
3. 更新文档说明
4. 记录变更日志

### 代码审查
1. 检查命名规范
2. 验证类型定义
3. 确认测试覆盖
4. 检查文档更新

---

*本文档将随着项目发展持续更新*
