# 数据过滤器插件 (Data Filter Plugin)

## 概述

这是一个用于 FlowData 平台的数据过滤器插件，支持基于复杂条件的数据过滤、批处理、空值处理和大小写敏感性控制。

## 功能特性

- **复杂过滤条件**: 支持 pandas query 表达式，如 `A > 2 and B == "test"`
- **批处理**: 可配置批处理大小，控制输出数据量
- **空值处理**: 可选择是否删除包含空值的行
- **大小写控制**: 支持大小写敏感和忽略大小写的字符串比较
- **安全验证**: 内置查询表达式安全验证，防止恶意代码执行
- **详细日志**: 完整的处理过程日志记录
- **性能监控**: 处理时间和数据量统计

## 安装方式

### 方式1: 本地插件包 (推荐)
1. 下载插件 ZIP 包
2. 在 FlowData 中导入插件包
3. 系统自动安装和注册

### 方式2: 本地独立应用
1. 确保系统已安装 Python 3.8+
2. 安装依赖: `pip install -r requirements.txt`
3. 启动应用: `python main.py`
4. 在 FlowData 中添加插件配置

## 配置参数

| 参数 | 类型 | 必需 | 默认值 | 描述 |
|------|------|------|--------|------|
| filterCondition | string | 是 | "1==1" | pandas query 表达式 |
| batchSize | integer | 否 | 1000 | 批处理大小 (1-10000) |
| dropNulls | boolean | 否 | false | 是否删除空值行 |
| caseSensitive | boolean | 否 | true | 字符串比较是否区分大小写 |

## 使用示例

### 基本过滤
```json
{
  "filterCondition": "A > 5"
}
```

### 复合条件
```json
{
  "filterCondition": "A > 2 and B == 'test' or C < 100",
  "batchSize": 500,
  "dropNulls": true
}
```

### 字符串过滤
```json
{
  "filterCondition": "B.str.contains('apple')",
  "caseSensitive": false
}
```

## 支持的查询表达式

### 数值比较
- `A > 5`
- `B <= 10`
- `C == 100`
- `D != 0`

### 字符串比较
- `B == "test"`
- `C.str.contains("pattern")`
- `D.str.startswith("prefix")`
- `E.str.endswith("suffix")`

### 逻辑运算
- `A > 2 and B < 10`
- `C == 5 or D == 6`
- `not (E == 0)`

### 空值检查
- `A.isna()`
- `B.notna()`

## 安全说明

插件内置了安全验证机制，防止恶意代码执行：

- 禁止使用 `__import__`、`exec`、`eval` 等危险函数
- 限制查询表达式长度
- 禁止访问双下划线属性
- 限制文件系统访问

## 性能优化建议

1. **合理设置批处理大小**: 根据内存情况调整 batchSize
2. **优化过滤条件**: 使用索引列进行过滤
3. **避免复杂表达式**: 简化查询条件提高性能
4. **监控内存使用**: 大数据量时注意内存消耗

## 错误处理

插件提供详细的错误信息和处理建议：

- 配置验证错误
- 数据格式错误
- 查询表达式错误
- 内存不足错误

## 开发信息

- **版本**: 1.0.0
- **作者**: FlowData Team
- **许可证**: MIT
- **Python版本**: >=3.8
- **依赖**: pandas>=1.3.0, numpy>=1.21.0

## 更新日志

### v1.0.0
- 初始版本发布
- 支持基本数据过滤功能
- 内置安全验证机制
- 完整的错误处理和日志记录

## 贡献指南

欢迎提交 Issue 和 Pull Request 来改进这个插件！

## 许可证

MIT License - 详见 LICENSE 文件
