# Biezhi SDK 0.1 版本开发计划

## 版本目标
实现 MVP（最小可行产品）版本，支持基本的插件与核心系统通信功能。

## 功能范围
- [x] 基础 SDK 结构设计
- [ ] `send_data(data: dict)` - 发送数据到核心或其他插件
- [ ] `receive_data()` - 接收输入数据
- [ ] `log_message(level: str, message: str)` - 记录日志（支持 debug、info、warning、error 级别）
- [ ] 仅限 TCP socket 通信（本地插件）
- [ ] 基础错误处理和异常管理

## 开发任务清单

### 1. 项目结构搭建
- [x] 创建 `biezhi/` 目录结构
- [x] 创建 `__init__.py` 文件
- [x] 创建 `core.py` 核心实现文件
- [x] 创建 `exceptions.py` 异常定义文件
- [x] 创建 `requirements.txt` 依赖文件

### 2. 核心通信实现
- [x] 实现 `SocketClient` 类
  - [x] TCP socket 连接管理
  - [x] 异步数据发送和接收
  - [x] 连接状态管理
  - [x] 错误重试机制

### 3. 基础功能实现
- [x] 实现 `send_data()` 函数
  - [x] 数据序列化（JSON）
  - [x] 异步发送
  - [x] 错误处理
- [x] 实现 `receive_data()` 函数
  - [x] 异步接收
  - [x] 数据反序列化
  - [x] 超时处理
- [x] 实现 `log_message()` 函数
  - [x] 数据序列化（JSON）
  - [x] 异步发送
  - [x] 错误处理

### 4. 异常处理
- [x] 定义自定义异常类
  - [x] `BiezhiConnectionError` - 连接错误
  - [x] `BiezhiDataError` - 数据错误
  - [x] `BiezhiTimeoutError` - 超时错误
- [x] 实现异常恢复机制

### 5. 配置管理
- [x] 环境变量配置
  - [x] `FLOWDATA_PLUGIN_PORT` - 插件端口
  - [x] `FLOWDATA_CORE_HOST` - 核心主机地址
- [x] 默认配置值
- [x] 配置验证

### 6. 测试和文档
- [x] 创建单元测试
- [x] 创建集成测试
- [x] 更新 API 文档
- [x] 创建使用示例

### 7. 集成验证
- [x] 与 FlowData Core 集成测试
- [x] 插件通信验证
- [x] 性能测试
- [x] 错误场景测试

## 技术实现细节

### 通信协议
- 使用 TCP socket 进行本地通信
- 数据格式：JSON 字符串 + 换行符
- 异步 I/O 操作
- 连接池管理

### 数据格式
```json
{
  "type": "data|log|status",
  "timestamp": "2024-01-01T00:00:00Z",
  "data": {...},
  "level": "info|debug|warning|error"
}
```

### 错误处理策略
- 连接失败：自动重试（最多3次）
- 数据错误：记录错误并抛出异常
- 超时：可配置超时时间，默认30秒

## 开发时间估算
- 项目结构搭建：0.5天
- 核心通信实现：1天
- 基础功能实现：1天
- 异常处理：0.5天
- 配置管理：0.5天
- 测试和文档：1天
- 集成验证：1天

**总计：5.5天**

## 验收标准
1. 插件能够成功连接到 FlowData Core
2. 数据发送和接收功能正常
3. 日志记录功能正常
4. 错误处理机制完善
5. 通过所有单元测试
6. 与示例插件集成成功

## 下一步计划
完成 0.1 版本后，计划在 0.2 版本中添加：
- `report_status()` 状态报告功能
- `get_context()` 上下文访问功能
- WebSocket 状态推送支持
- 多 AI 配置支持
