#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据过滤器插件主程序

这个插件实现了基于条件的数据过滤功能，支持：
1. 复杂的pandas query表达式
2. 批处理
3. 空值处理
4. 大小写敏感控制
"""

import pandas as pd
import numpy as np
import json
import re
import logging
from typing import Dict, Any, Union, List
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataFilterPlugin:
    """数据过滤器插件类"""
    
    def __init__(self):
        """初始化插件"""
        self.name = "DataFilter"
        self.version = "1.0.0"
        self.supported_formats = ['json', 'csv', 'parquet']
        logger.info(f"初始化 {self.name} 插件 v{self.version}")
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """
        验证配置参数
        
        Args:
            config: 配置参数字典
            
        Returns:
            bool: 配置是否有效
        """
        required_fields = ['filterCondition']
        for field in required_fields:
            if field not in config:
                logger.error(f"缺少必需的配置字段: {field}")
                return False
        
        # 验证过滤条件
        if not isinstance(config['filterCondition'], str):
            logger.error("过滤条件必须是字符串")
            return False
        
        # 验证批处理大小
        if 'batchSize' in config:
            try:
                batch_size = int(config['batchSize'])
                if batch_size < 1 or batch_size > 10000:
                    logger.error("批处理大小必须在1-10000之间")
                    return False
            except (ValueError, TypeError):
                logger.error("批处理大小必须是整数")
                return False
        
        logger.info("配置验证通过")
        return True
    
    def sanitize_query(self, query: str) -> str:
        """
        清理和验证pandas query表达式
        
        Args:
            query: 原始查询表达式
            
        Returns:
            str: 清理后的表达式
        """
        # 移除危险的函数调用
        dangerous_patterns = [
            r'__.*__',  # 双下划线属性
            r'import\s+',  # import语句
            r'exec\s*\(',  # exec函数
            r'eval\s*\(',  # eval函数
            r'open\s*\(',  # open函数
            r'file\s*\(',  # file函数
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, query, re.IGNORECASE):
                raise ValueError(f"查询表达式包含不允许的模式: {pattern}")
        
        # 基本的安全检查
        if len(query) > 1000:  # 限制表达式长度
            raise ValueError("查询表达式过长")
        
        return query.strip()
    
    def process_data(self, data: Union[pd.DataFrame, List[Dict], str], 
                    config: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理输入数据
        
        Args:
            data: 输入数据，可以是DataFrame、字典列表或JSON字符串
            config: 配置参数
            
        Returns:
            Dict: 处理结果，包含状态、数据和元信息
        """
        start_time = datetime.now()
        
        try:
            # 验证配置
            if not self.validate_config(config):
                return {
                    'success': False,
                    'error': '配置验证失败',
                    'data': None,
                    'metadata': {}
                }
            
            # 数据预处理
            df = self._prepare_data(data)
            if df is None:
                return {
                    'success': False,
                    'error': '数据预处理失败',
                    'data': None,
                    'metadata': {}
                }
            
            original_count = len(df)
            logger.info(f"开始处理数据，原始数据量: {original_count}")
            
            # 应用过滤条件
            df = self._apply_filter(df, config)
            if df is None:
                return {
                    'success': False,
                    'error': '应用过滤条件失败',
                    'data': None,
                    'metadata': {}
                }
            
            # 批处理
            df = self._apply_batch_processing(df, config)
            
            # 空值处理
            df = self._handle_nulls(df, config)
            
            # 大小写处理
            df = self._handle_case_sensitivity(df, config)
            
            filtered_count = len(df)
            logger.info(f"过滤完成，结果数据量: {filtered_count}")
            
            # 准备输出数据
            output_data = self._prepare_output(df, config)
            
            # 计算处理时间
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # 构建元信息
            metadata = {
                'original_count': original_count,
                'filtered_count': filtered_count,
                'filtered_percentage': round((filtered_count / original_count) * 100, 2) if original_count > 0 else 0,
                'processing_time_seconds': round(processing_time, 3),
                'filter_condition': config['filterCondition'],
                'batch_size': config.get('batchSize', 1000),
                'drop_nulls': config.get('dropNulls', False),
                'case_sensitive': config.get('caseSensitive', True),
                'timestamp': datetime.now().isoformat()
            }
            
            return {
                'success': True,
                'data': output_data,
                'metadata': metadata,
                'error': None
            }
            
        except Exception as e:
            error_msg = f"数据处理失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return {
                'success': False,
            'error': error_msg,
                'data': None,
                'metadata': {
                    'timestamp': datetime.now().isoformat(),
                    'error_type': type(e).__name__
                }
            }
    
    def _prepare_data(self, data: Union[pd.DataFrame, List[Dict], str]) -> pd.DataFrame:
        """
        准备数据，转换为DataFrame
        
        Args:
            data: 输入数据
            
        Returns:
            pd.DataFrame: 转换后的DataFrame
        """
        try:
            if isinstance(data, pd.DataFrame):
                return data.copy()
            elif isinstance(data, list):
                return pd.DataFrame(data)
            elif isinstance(data, str):
                # 尝试解析JSON字符串
                try:
                    json_data = json.loads(data)
                    if isinstance(json_data, list):
                        return pd.DataFrame(json_data)
                    elif isinstance(json_data, dict):
                        return pd.DataFrame([json_data])
                    else:
                        raise ValueError("JSON数据格式不支持")
                except json.JSONDecodeError:
                    raise ValueError("无法解析JSON字符串")
            else:
                raise ValueError(f"不支持的数据类型: {type(data)}")
        except Exception as e:
            logger.error(f"数据预处理失败: {str(e)}")
            return None
    
    def _apply_filter(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        应用过滤条件
        
        Args:
            df: 输入DataFrame
            config: 配置参数
            
        Returns:
            pd.DataFrame: 过滤后的DataFrame
        """
        try:
            filter_condition = config['filterCondition']
            
            # 清理查询表达式
            safe_condition = self.sanitize_query(filter_condition)
            
            # 应用过滤条件
            if safe_condition == "1==1":
                logger.info("使用默认过滤条件，不过滤数据")
                return df
            
            # 使用pandas query进行过滤
            filtered_df = df.query(safe_condition)
            logger.info(f"应用过滤条件: {safe_condition}")
            
            return filtered_df
            
        except Exception as e:
            logger.error(f"应用过滤条件失败: {str(e)}")
            return None
    
    def _apply_batch_processing(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        应用批处理
        
        Args:
            df: 输入DataFrame
            config: 配置参数
            
        Returns:
            pd.DataFrame: 批处理后的DataFrame
        """
        batch_size = config.get('batchSize', 1000)
        
        if len(df) > batch_size:
            logger.info(f"应用批处理，限制输出为前 {batch_size} 条记录")
            return df.head(batch_size)
        
        return df
    
    def _handle_nulls(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        处理空值
        
        Args:
            df: 输入DataFrame
            config: 配置参数
            
        Returns:
            pd.DataFrame: 处理空值后的DataFrame
        """
        drop_nulls = config.get('dropNulls', False)
        
        if drop_nulls:
            original_count = len(df)
            df = df.dropna()
            dropped_count = original_count - len(df)
            if dropped_count > 0:
                logger.info(f"删除了 {dropped_count} 行包含空值的记录")
        
        return df
    
    def _handle_case_sensitivity(self, df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """
        处理大小写敏感性
        
        Args:
            df: 输入DataFrame
            config: 配置参数
            
        Returns:
            pd.DataFrame: 处理后的DataFrame
        """
        case_sensitive = config.get('caseSensitive', True)
        
        if not case_sensitive:
            # 对于字符串列，转换为小写
            for col in df.select_dtypes(include=['object']):
                df[col] = df[col].astype(str).str.lower()
            logger.info("已转换为小写以忽略大小写")
        
        return df
    
    def _prepare_output(self, df: pd.DataFrame, config: Dict[str, Any]) -> Union[List[Dict], str]:
        """
        准备输出数据
        
        Args:
            df: 输入DataFrame
            config: 配置参数
            
        Returns:
            输出数据
        """
        # 转换为字典列表
        output_data = df.to_dict('records')
        
        # 如果数据量很大，可以考虑压缩或分块
        if len(output_data) > 10000:
            logger.warning("输出数据量较大，建议考虑分块处理")
        
        return output_data

# 全局插件实例
plugin_instance = DataFilterPlugin()

def process_data(data: Union[pd.DataFrame, List[Dict], str], 
                config: Dict[str, Any]) -> Dict[str, Any]:
    """
    插件主函数，供FlowData调用
    
    Args:
        data: 输入数据
        config: 配置参数
        
    Returns:
        Dict: 处理结果
    """
    return plugin_instance.process_data(data, config)

def get_plugin_info() -> Dict[str, Any]:
    """
    获取插件信息
    
    Returns:
        Dict: 插件信息
    """
    return {
        'name': plugin_instance.name,
        'version': plugin_instance.version,
        'description': '基于条件的数据过滤器，支持复杂的pandas表达式',
        'supported_formats': plugin_instance.supported_formats,
        'author': 'FlowData Team',
        'license': 'MIT'
    }

if __name__ == "__main__":
    # 测试代码
    print("=== 数据过滤器插件测试 ===")
    
    # 测试数据
    test_data = [
        {'A': 1, 'B': 'apple', 'C': 10.5},
        {'A': 2, 'B': 'banana', 'C': 20.3},
        {'A': 3, 'B': 'cherry', 'C': 15.7},
        {'A': 4, 'B': 'date', 'C': 8.9},
        {'A': 5, 'B': 'elderberry', 'C': 25.1}
    ]
    
    # 测试配置
    test_config = {
        'filterCondition': 'A > 2 and C > 15',
        'batchSize': 3,
        'dropNulls': False,
        'caseSensitive': True
    }
    
    print(f"测试数据: {json.dumps(test_data, indent=2, ensure_ascii=False)}")
    print(f"测试配置: {json.dumps(test_config, indent=2, ensure_ascii=False)}")
    print()
    
    # 执行测试
    try:
        result = process_data(test_data, test_config)
        print("=== 测试结果 ===")
        print(f"成功: {result['success']}")
        if result['success']:
            print(f"过滤后数据: {json.dumps(result['data'], indent=2, ensure_ascii=False)}")
            print(f"元信息: {json.dumps(result['metadata'], indent=2, ensure_ascii=False)}")
        else:
            print(f"错误: {result['error']}")
    except Exception as e:
        print(f"测试失败: {str(e)}")
    
    print()
    print("=== 插件信息 ===")
    plugin_info = get_plugin_info()
    print(json.dumps(plugin_info, indent=2, ensure_ascii=False))
