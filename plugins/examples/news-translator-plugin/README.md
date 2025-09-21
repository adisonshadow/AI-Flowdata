# 新闻AI翻译插件 (News AI Translator Plugin)

## 概述

这是一个用于 FlowData 平台的新闻AI翻译插件，能够接收推送来的新闻数据集合，利用AI技术将标题和内容翻译成目标语言。插件支持多种AI模型和语言，提供灵活的配置选项和批量处理能力。

## 功能特性

- **多语言支持**: 支持英语、中文、日语、韩语、法语、德语、西班牙语、俄语、阿拉伯语、葡萄牙语
- **多种AI模型**: 支持OpenAI GPT-4/3.5、Anthropic Claude、Google Gemini
- **灵活翻译模式**: 可选择仅翻译标题、仅翻译内容或两者都翻译
- **批量处理**: 支持批量翻译，可配置批处理大小
- **错误重试**: 内置重试机制，提高翻译成功率
- **格式保持**: 可选择是否保持原文的HTML标签和格式
- **性能优化**: 支持并发处理和流式处理

## 安装方式

### 方式1: 本地插件包 (推荐)
1. 下载插件 ZIP 包
2. 在 FlowData 中导入插件包
3. 系统自动安装到内置Python环境

### 方式2: 本地独立应用
1. 确保系统已安装 Python 3.8+
2. 安装依赖: `pip install -r requirements.txt`
3. 启动应用: `python main.py`
4. 在 FlowData 中添加插件配置

## 配置参数

### 基础配置

| 参数 | 类型 | 必需 | 默认值 | 描述 |
|------|------|------|--------|------|
| target_language | select | 是 | "en" | 目标语言 |
| ai_model | select | 是 | "openai-gpt4" | AI模型选择 |
| translation_mode | radio | 是 | "both" | 翻译模式 |
| preserve_formatting | switch | 否 | true | 保持原文格式 |
| batch_size | inputNumber | 否 | 10 | 批处理大小 |
| max_retries | inputNumber | 否 | 3 | 重试次数 |

### 高级配置

| 参数 | 类型 | 默认值 | 描述 |
|------|------|--------|------|
| temperature | slider | 0.7 | AI模型创造性参数 |
| max_tokens | inputNumber | 2000 | 最大令牌数 |
| concurrency_limit | inputNumber | 3 | 并发限制 |

## 使用示例

### 基本翻译
```json
{
  "target_language": "en",
  "ai_model": "openai-gpt4",
  "translation_mode": "both",
  "batch_size": 5
}
```

### 高级配置
```json
{
  "target_language": "ja",
  "ai_model": "anthropic-claude",
  "translation_mode": "title_only",
  "preserve_formatting": true,
  "batch_size": 20,
  "max_retries": 5,
  "custom_prompt": "请将以下中文新闻标题翻译成日语，保持新闻的专业性",
  "advanced_settings": {
    "temperature": 0.5,
    "max_tokens": 1000,
    "concurrency_limit": 5
  }
}
```

## 输入数据格式

插件接受以下格式的新闻数据：

```json
[
  {
    "id": "unique_id",
    "title": "新闻标题",
    "content": "新闻内容",
    "source_language": "zh",
    "publish_time": "2024-01-15T10:00:00Z",
    "author": "作者",
    "category": "分类",
    "url": "链接",
    "metadata": {}
  }
]
```

## 输出数据格式

插件输出翻译结果，包含：

```json
{
  "success": true,
  "data": [
    {
      "original_item": {...},
      "title_translated": "Translated Title",
      "content_translated": "Translated Content",
      "target_language": "en",
      "translation_time": "2024-01-15T10:30:00Z",
      "ai_model": "openai-gpt4",
      "confidence_score": 0.95,
      "processing_time": 2.5,
      "error_message": null
    }
  ],
  "metadata": {
    "total_items": 1,
    "success_count": 1,
    "error_count": 0,
    "success_rate": 100.0,
    "processing_time_seconds": 2.5,
    "target_language": "en",
    "ai_model": "openai-gpt4",
    "translation_mode": "both"
  }
}
```

## 支持的AI模型

### OpenAI
- **GPT-4**: 最高质量翻译，适合重要内容
- **GPT-3.5**: 平衡质量和速度，适合一般用途

### Anthropic
- **Claude**: 高质量翻译，对中文支持良好

### Google
- **Gemini**: 多语言支持，翻译质量稳定

## 语言支持

| 语言代码 | 语言名称 | 支持程度 |
|----------|----------|----------|
| en | 英语 | ⭐⭐⭐⭐⭐ |
| zh | 中文 | ⭐⭐⭐⭐⭐ |
| ja | 日语 | ⭐⭐⭐⭐ |
| ko | 韩语 | ⭐⭐⭐⭐ |
| fr | 法语 | ⭐⭐⭐⭐ |
| de | 德语 | ⭐⭐⭐⭐ |
| es | 西班牙语 | ⭐⭐⭐⭐ |
| ru | 俄语 | ⭐⭐⭐ |
| ar | 阿拉伯语 | ⭐⭐⭐ |
| pt | 葡萄牙语 | ⭐⭐⭐ |

## 性能优化建议

1. **合理设置批处理大小**: 根据API限制和性能需求调整
2. **选择合适的AI模型**: 重要内容使用高质量模型，一般内容使用经济模型
3. **启用并发处理**: 提高批量翻译效率
4. **使用缓存**: 避免重复翻译相同内容
5. **监控API使用**: 注意API调用频率限制

## 错误处理

插件提供完善的错误处理机制：

- **重试机制**: 自动重试失败的翻译请求
- **错误分类**: 区分网络错误、API错误、内容错误等
- **部分成功**: 支持部分内容翻译成功的情况
- **详细日志**: 记录完整的错误信息和处理过程

## 安全特性

- **输入验证**: 验证新闻数据的完整性和格式
- **内容过滤**: 过滤不安全的或不当的内容
- **API密钥管理**: 通过FlowData上下文安全管理API密钥
- **沙箱环境**: 在安全的Python环境中运行

## 开发信息

- **版本**: 1.0.0
- **作者**: FlowData Team
- **许可证**: MIT
- **Python版本**: >=3.8
- **依赖**: flowdata, openai, anthropic, google-generativeai, pydantic, tenacity

## 更新日志

### v1.0.0
- 初始版本发布
- 支持多种AI模型
- 多语言翻译功能
- 批量处理能力
- 错误重试机制

## 贡献指南

欢迎提交 Issue 和 Pull Request 来改进这个插件！

## 许可证

MIT License - 详见 LICENSE 文件
