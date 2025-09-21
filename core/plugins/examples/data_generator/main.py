"""
数据生成器插件
生成测试用的带噪声数据
"""

import json
import random
import math
from datetime import datetime
from typing import Dict, Any, List

class DataGeneratorPlugin:
    """数据生成器插件"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.data_type = config.get('data_type', 'noisy_signal')
        self.length = config.get('length', 20)
        self.noise_level = config.get('noise_level', 0.3)
    
    def execute(self, inputs: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """执行插件"""
        try:
            # 生成数据
            raw_data = self._generate_data()
            
            # 设置结果
            result = {
                'raw_data': raw_data,
                'metadata': {
                    'data_type': self.data_type,
                    'length': self.length,
                    'noise_level': self.noise_level,
                    'generated_at': datetime.now().isoformat()
                }
            }
            
            return result
            
        except Exception as e:
            return {
                'error': str(e),
                'raw_data': [],
                'metadata': {
                    'data_type': self.data_type,
                    'length': self.length,
                    'noise_level': self.noise_level,
                    'generated_at': datetime.now().isoformat()
                }
            }
    
    def _generate_data(self) -> List[float]:
        """生成数据"""
        if self.data_type == 'noisy_signal':
            return self._generate_noisy_signal()
        elif self.data_type == 'random':
            return self._generate_random_data()
        elif self.data_type == 'sine_wave':
            return self._generate_sine_wave()
        else:
            return self._generate_noisy_signal()
    
    def _generate_noisy_signal(self) -> List[float]:
        """生成带噪声的信号"""
        # 生成基础信号（正弦波 + 线性趋势）
        base_signal = []
        for i in range(self.length):
            # 正弦波分量
            sine_component = math.sin(2 * math.pi * i / self.length)
            # 线性趋势分量
            trend_component = i / self.length
            # 组合信号
            base_value = sine_component + trend_component
            base_signal.append(base_value)
        
        # 添加噪声
        noisy_signal = []
        for base_value in base_signal:
            # 计算噪声幅度
            noise_amplitude = self.noise_level * max(abs(x) for x in base_signal)
            # 添加随机噪声
            noise = random.uniform(-noise_amplitude, noise_amplitude)
            noisy_value = base_value + noise
            noisy_signal.append(round(noisy_value, 3))
        
        return noisy_signal
    
    def _generate_random_data(self) -> List[float]:
        """生成随机数据"""
        return [round(random.uniform(0, 10), 3) for _ in range(self.length)]
    
    def _generate_sine_wave(self) -> List[float]:
        """生成正弦波数据"""
        return [round(math.sin(2 * math.pi * i / self.length), 3) for i in range(self.length)]
