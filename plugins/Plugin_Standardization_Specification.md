# FlowData 插件标准化规范

## 概述

本文档定义了 FlowData 平台的插件标准化规范，包括插件的添加方式、配置格式、通信协议、部署模式等。插件系统采用类似 npm 的包管理方式，支持多种部署和运行模式。

## 1. 插件添加方式

### 1.1 本地算子插件包 (Local Operator Plugin Package)
- **类型**: 自动实例 (Auto Instance)
- **格式**: ZIP 压缩包
- **内容**: 
  - 插件配置文件 (`plugin.json` 或 `plugin.yaml`)
  - Python 源代码
  - 依赖清单 (`requirements.txt`)
  - 文档和示例
- **特点**: 
  - 仅支持 Python 代码模式
  - 自动安装到内置 Python 环境
  - 自动注册到调度中心
  - 支持热更新

### 1.2 本地独立算子应用 (Local Standalone Operator)
- **类型**: 手动实例 (Manual Instance)
- **格式**: 独立应用程序
- **内容**: 
  - 插件配置文件 (`plugin.json` 或 `plugin.yaml`)
  - 可执行程序或脚本
  - 启动说明文档
- **特点**: 
  - 独立进程运行
  - 需要手动启动和管理
  - 通过进程间通信与调度中心交互
  - 支持多种编程语言

### 1.3 远程算子应用 (Remote Operator Application)
- **类型**: 手动实例 (Manual Instance)
- **格式**: 远程服务 URL
- **内容**: 
  - 插件配置文件 (`plugin.json` 或 `plugin.yaml`)
  - 远程服务端点
- **特点**: 
  - 运行在远程服务器
  - 通过 HTTP/gRPC 等协议通信
  - 支持负载均衡和高可用
  - 需要网络连接

### 1.4 插件库下载 (Plugin Repository)
- **类型**: 混合模式
- **来源**: 官方插件库、第三方插件库
- **内容**: 
  - 插件包 (ZIP) 或应用
  - 元数据和版本信息
  - 评分和评论
- **特点**: 
  - 自动下载和安装
  - 版本管理和更新
  - 社区支持和维护

## 2. 插件配置文件格式

### 2.1 基础结构

```json
{
  "name": "plugin-name",
  "version": "1.0.0",
  "description": "插件描述",
  "author": "作者信息",
  "license": "MIT",
  "type": "operator",
  "category": "data-processing",
  "tags": ["data", "processing", "filter"],
  "homepage": "https://github.com/example/plugin",
  "repository": {
    "type": "git",
    "url": "https://github.com/example/plugin.git"
  },
  "bugs": {
    "url": "https://github.com/example/plugin/issues"
  },
  "engines": {
    "flowdata": ">=1.0.0",
    "node": ">=16.0.0"
  }
}
```

### 2.2 通信协议配置

```json
{
  "communication": {
    "protocol": "http",
    "endpoint": "http://localhost:8080/api/process",
    "method": "POST",
    "timeout": 30000,
    "retry": {
      "maxAttempts": 3,
      "backoff": "exponential"
    },
    "extensions": {
      "grpc": {
        "enabled": false,
        "protoFile": "plugin.proto",
        "service": "PluginService"
      },
      "websocket": {
        "enabled": false,
        "url": "ws://localhost:8080/ws"
      }
    }
  }
}
```

### 2.3 Python 环境配置

```json
{
  "python": {
    "enabled": true,
    "version": ">=3.8",
    "dependencies": [
      "pandas>=1.3.0",
      "numpy>=1.21.0",
      "scikit-learn>=1.0.0"
    ],
    "requirementsFile": "requirements.txt",
    "entryPoint": "main.py",
    "mainFunction": "process_data",
    "sandbox": {
      "enabled": true,
      "maxMemory": "512MB",
      "maxExecutionTime": 300,
      "allowedModules": ["pandas", "numpy", "sklearn"]
    }
  }
}
```

### 2.4 本地应用配置

```json
{
  "localApp": {
    "enabled": false,
    "executable": "./plugin-app",
    "workingDirectory": "./",
    "environment": {
      "NODE_ENV": "production",
      "PLUGIN_PORT": "8080"
    },
    "startupScript": "start.sh",
    "healthCheck": {
      "endpoint": "/health",
      "interval": 5000,
      "timeout": 3000
    },
    "ipc": {
      "type": "tcp",
      "port": 8080,
      "protocol": "http"
    }
  }
}
```

### 2.5 数据推送配置

```json
{
  "dataPush": {
    "mode": "full", // "full" | "summary"
    "summary": {
      "enabled": false,
      "storage": {
        "type": "redis",
        "host": "localhost",
        "port": 6379,
        "database": 0,
        "keyPrefix": "flowdata:plugin:"
      },
      "metadata": {
        "includeRowCount": true,
        "includeSchema": true,
        "includeSample": true,
        "sampleSize": 100
      }
    },
    "full": {
      "chunkSize": 1000,
      "compression": "gzip",
      "format": "json"
    }
  }
}
```

### 2.6 安全配置

```json
{
  "security": {
    "authentication": {
      "type": "token",
      "token": "your-secret-token",
      "expiresIn": "24h"
    },
    "encryption": {
      "enabled": false,
      "algorithm": "AES-256",
      "key": "your-encryption-key"
    },
    "salt": "random-salt-string",
    "rateLimit": {
      "enabled": true,
      "maxRequests": 100,
      "windowMs": 60000
    }
  }
}
```

### 2.7 节点配置

```json
{
  "node": {
    "type": "processor",
    "inputs": ["数据"],
    "outputs": ["处理结果"],
    "configSchema": {
      "type": "object",
      "properties": {
        "filterCondition": {
          "type": "string",
          "title": "过滤条件",
          "description": "数据过滤的SQL条件表达式",
          "default": "1=1"
        },
        "batchSize": {
          "type": "integer",
          "title": "批处理大小",
          "description": "每次处理的数据条数",
          "minimum": 1,
          "maximum": 10000,
          "default": 1000
        }
      },
      "required": ["filterCondition"]
    },
    "ui": {
      "icon": "filter",
      "color": "#38a169",
      "category": "数据处理"
    }
  }
}
```

## 3. 通信协议扩展

### 3.1 基础协议支持
- **HTTP/HTTPS**: RESTful API 调用
- **WebSocket**: 实时双向通信
- **gRPC**: 高性能 RPC 调用

### 3.2 扩展协议机制
```json
{
  "protocolExtensions": {
    "grpc": {
      "enabled": true,
      "protoFile": "plugin.proto",
      "services": ["DataProcessor", "StreamProcessor"],
      "options": {
        "maxReceiveMessageLength": 10485760,
        "maxSendMessageLength": 10485760
      }
    },
    "mqtt": {
      "enabled": false,
      "broker": "mqtt://localhost:1883",
      "topics": ["flowdata/input", "flowdata/output"],
      "qos": 1
    },
    "kafka": {
      "enabled": false,
      "brokers": ["localhost:9092"],
      "topics": ["flowdata-input", "flowdata-output"],
      "groupId": "flowdata-plugin"
    }
  }
}
```

## 4. 部署和运行模式

### 4.1 自动实例 (Auto Instance)
- 插件包自动解压和安装
- Python 代码自动加载到内置环境
- 自动注册到调度中心
- 支持热更新和版本管理
- 适合轻量级插件

### 4.2 手动实例 (Manual Instance)
- 需要手动启动应用
- 独立进程运行
- 通过健康检查监控状态
- 支持高可用和负载均衡
- 适合重型插件和分布式部署

## 5. 插件生命周期管理

### 5.1 安装阶段
1. 验证插件包完整性
2. 检查依赖和兼容性
3. 解压和安装文件
4. 注册插件到系统

### 5.2 启动阶段
1. 初始化插件环境
2. 建立与调度中心的连接
3. 注册节点类型和配置
4. 启动健康检查

### 5.3 运行阶段
1. 接收和执行任务
2. 处理数据流
3. 返回结果和状态
4. 监控性能和资源

### 5.4 停止阶段
1. 优雅关闭连接
2. 清理资源
3. 保存状态
4. 注销插件

## 6. 错误处理和监控

### 6.1 错误类型
- **配置错误**: 配置文件格式或内容错误
- **依赖错误**: 缺少必要的依赖包
- **运行时错误**: 执行过程中的异常
- **通信错误**: 网络或协议相关错误

### 6.2 监控指标
- 响应时间
- 吞吐量
- 错误率
- 资源使用率
- 健康状态

## 7. 最佳实践

### 7.1 插件开发
- 遵循单一职责原则
- 提供完整的配置验证
- 实现优雅的错误处理
- 添加详细的日志记录
- 提供完整的文档和示例

### 7.2 配置管理
- 使用环境变量管理敏感信息
- 提供合理的默认值
- 支持配置热更新
- 实现配置验证和回滚

### 7.3 性能优化
- 实现数据流式处理
- 使用适当的批处理大小
- 实现缓存机制
- 优化内存使用

## 8. 示例插件

### 8.1 简单数据过滤器
```python
# main.py
import pandas as pd
import json

def process_data(data, config):
    """
    处理输入数据
    
    Args:
        data: 输入数据 (DataFrame)
        config: 配置参数
        
    Returns:
        处理后的数据
    """
    try:
        # 应用过滤条件
        if config.get('filterCondition'):
            data = data.query(config['filterCondition'])
        
        # 批处理
        batch_size = config.get('batchSize', 1000)
        if len(data) > batch_size:
            data = data.head(batch_size)
            
        return data.to_dict('records')
        
    except Exception as e:
        raise Exception(f"数据处理失败: {str(e)}")

if __name__ == "__main__":
    # 测试代码
    test_data = pd.DataFrame({'A': [1, 2, 3, 4, 5], 'B': ['a', 'b', 'c', 'd', 'e']})
    test_config = {'filterCondition': 'A > 2', 'batchSize': 3}
    result = process_data(test_data, test_config)
    print(json.dumps(result, indent=2))
```

### 8.2 插件配置文件
```json
{
  "name": "data-filter",
  "version": "1.0.0",
  "description": "基于条件的数据过滤器",
  "type": "operator",
  "category": "data-processing",
  "python": {
    "enabled": true,
    "dependencies": ["pandas>=1.3.0"],
    "entryPoint": "main.py",
    "mainFunction": "process_data"
  },
  "node": {
    "type": "processor",
    "inputs": ["数据"],
    "outputs": ["过滤后数据"],
    "configSchema": {
      "type": "object",
      "properties": {
        "filterCondition": {
          "type": "string",
          "title": "过滤条件",
          "description": "pandas query 表达式",
          "default": "1==1"
        },
        "batchSize": {
          "type": "integer",
          "title": "批处理大小",
          "minimum": 1,
          "maximum": 10000,
          "default": 1000
        }
      }
    }
  }
}
```

## 9. 总结

本规范定义了 FlowData 插件系统的完整标准，包括：

1. **四种插件添加方式**，满足不同部署需求
2. **标准化的配置文件格式**，类似 npm package.json
3. **灵活的通信协议支持**，可扩展更多协议
4. **自动和手动两种实例模式**，适应不同场景
5. **完整的安全和监控机制**，确保系统稳定运行

通过遵循这些规范，开发者可以创建高质量、可维护的插件，用户可以获得一致、可靠的插件体验。
