# FlowData Web 前端

这是 FlowData 项目的 Web 前端部分，使用 React + TypeScript + Vite + Chakra UI + React Flow 构建。

## 🚀 快速开始

### 1. 安装依赖
```bash
cd web
npm install
```

### 2. 启动开发服务器
```bash
npm run dev
```

### 3. 打开浏览器
访问 [http://localhost:3000](http://localhost:3000)

## 📁 项目结构

```
web/
├── src/
│   ├── components/          # 组件
│   │   └── CustomNode.tsx  # 自定义节点组件
│   ├── data/               # 数据
│   │   └── mockPlugins.ts  # 模拟插件数据
│   ├── pages/              # 页面
│   │   ├── ProjectList.tsx # 项目列表页
│   │   └── FlowchartDesigner.tsx # 流程图设计器
│   ├── App.tsx             # 主应用组件
│   ├── main.tsx            # 应用入口
│   └── theme.ts            # 主题配置
├── package.json            # 依赖配置
├── vite.config.ts          # Vite 配置
└── tsconfig.json           # TypeScript 配置
```

## ✨ 功能特性

### 项目列表页
- 显示所有项目
- 创建新项目
- 打开设计器
- 删除项目
- 浅色/深色主题切换

### 流程图设计器
- 可视化节点编辑
- 拖拽连接节点
- 插件库选择
- 节点配置面板
- 数据预览面板
- 画布导航控制

### 模拟插件
- **数据采集**: CSV读取器、JSON读取器、API采集器、数据库读取器
- **数据处理**: 数据过滤器、转换器、验证器、合并器
- **数据计算**: 统计计算器、数学计算器、聚合计算器
- **数据存储**: CSV写入器、JSON写入器、数据库写入器
- **报告生成**: 图表生成器、报告生成器、仪表板生成器

## 🎨 界面设计

### Header 布局
- **第一行**: Logo + 项目名称 | 主题切换 + 设置
- **第二行**: 返回/撤销/重做/添加节点 | 可用性检查/执行/部署

### 画布导航
- 左下角垂直排列的导航控制
- 放大/缩小、适合画布、1:1显示

### 节点设计
- 状态指示点（蓝色运行中、绿色成功、黄色警告、红色错误）
- 可折叠的配置面板
- 可折叠的预览面板
- 输入/输出连接桩

## 🔧 开发说明

### 技术栈
- **前端框架**: React 18 + TypeScript
- **构建工具**: Vite
- **UI 组件库**: Chakra UI
- **流程图**: React Flow
- **状态管理**: React Hooks
- **路由**: React Router

### 开发命令
```bash
# 开发模式
npm run dev

# 构建生产版本
npm run build

# 预览构建结果
npm run preview

# 代码检查
npm run lint
```

## 📱 响应式设计

- **桌面端**: 完整的三栏布局
- **平板端**: 面板可折叠
- **移动端**: 单列布局，触摸优化

## 🎯 下一步开发

1. **AI 配置界面**: 集成 OpenAI、Claude 等 AI 模型
2. **调度中心**: 实现任务调度和状态管理
3. **Python 引擎**: 集成 Python 脚本执行
4. **数据存储**: 实现 LocalStorage 和 IndexedDB
5. **导入导出**: 支持 YAML 格式

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 创建 Pull Request

---

*这是一个演示版本，展示了 FlowData 的基本界面和功能*
