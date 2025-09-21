"""
中位数降噪插件
使用滑动窗口中位数对数据进行降噪处理
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Union
import statistics

class MedianDenoiserPlugin:
    """中位数降噪插件"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.window_size = config.get('window_size', 5)
        self.padding_method = config.get('padding_method', 'edge')
        
        # 确保窗口大小为奇数
        if self.window_size % 2 == 0:
            self.window_size += 1
            print(f"警告：窗口大小调整为奇数: {self.window_size}")
    
    def execute(self, inputs: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """执行插件"""
        try:
            # 获取输入数据
            data = inputs.get('data', [])
            
            if not data:
                return {
                    'denoised_data': [],
                    'metadata': {
                        'window_size': self.window_size,
                        'padding_method': self.padding_method,
                        'denoised_count': 0,
                        'timestamp': datetime.now().isoformat()
                    }
                }
            
            # 验证数据类型
            if not all(isinstance(x, (int, float)) for x in data):
                return {
                    'error': '输入数据必须全部为数值类型',
                    'denoised_data': [],
                    'metadata': {
                        'window_size': self.window_size,
                        'padding_method': self.padding_method,
                        'denoised_count': 0,
                        'timestamp': datetime.now().isoformat()
                    }
                }
            
            # 执行降噪
            denoised_data = self._apply_median_filter(data)
            
            # 设置结果
            result = {
                'denoised_data': denoised_data,
                'metadata': {
                    'window_size': self.window_size,
                    'padding_method': self.padding_method,
                    'denoised_count': len(denoised_data),
                    'original_count': len(data),
                    'timestamp': datetime.now().isoformat()
                }
            }
            
            return result
            
        except Exception as e:
            return {
                'error': str(e),
                'denoised_data': [],
                'metadata': {
                    'window_size': self.window_size,
                    'padding_method': self.padding_method,
                    'denoised_count': 0,
                    'timestamp': datetime.now().isoformat()
                }
            }
    
    def _apply_median_filter(self, data: List[Union[int, float]]) -> List[float]:
        """应用中位数滤波器"""
        if len(data) < self.window_size:
            # 数据长度小于窗口大小，直接返回原数据
            return [float(x) for x in data]
        
        denoised_data = []
        half_window = self.window_size // 2
        
        for i in range(len(data)):
            # 确定窗口范围
            start = max(0, i - half_window)
            end = min(len(data), i + half_window + 1)
            
            # 获取窗口内的数据
            window_data = data[start:end]
            
            # 计算中位数
            median_value = statistics.median(window_data)
            denoised_data.append(float(median_value))
        
        return denoised_data
    
    def _pad_data(self, data: List[Union[int, float]], method: str = "edge") -> List[Union[int, float]]:
        """填充数据边界（用于扩展的填充方法）"""
        if method == "edge":
            # 边缘填充：用边界值填充
            return [data[0]] * half_window + data + [data[-1]] * half_window
        elif method == "reflect":
            # 反射填充：镜像边界值
            left_pad = data[1:half_window+1][::-1]
            right_pad = data[-half_window-1:-1][::-1]
            return left_pad + data + right_pad
        elif method == "symmetric":
            # 对称填充：对称边界值
            left_pad = data[:half_window][::-1]
            right_pad = data[-half_window:][::-1]
            return left_pad + data + right_pad
        elif method == "wrap":
            # 环绕填充：循环边界值
            left_pad = data[-half_window:]
            right_pad = data[:half_window]
            return left_pad + data + right_pad
        else:
            # 默认边缘填充
            return [data[0]] * half_window + data + [data[-1]] * half_window
