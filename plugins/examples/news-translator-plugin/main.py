#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新闻AI翻译插件主程序

这个插件实现了新闻标题和内容的AI翻译功能，支持：
1. 多种AI模型（OpenAI、Anthropic、Google Gemini）
2. 多语言翻译
3. 批量处理
4. 错误重试和恢复
5. 与FlowData数据调度中心集成
"""

import json
import time
import re
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# 导入FlowData SDK
import flowdata

class AIModel(Enum):
    """AI模型枚举"""
    OPENAI_GPT4 = "openai-gpt4"
    OPENAI_GPT35 = "openai-gpt35"
    ANTHROPIC_CLAUDE = "anthropic-claude"
    GOOGLE_GEMINI = "google-gemini"

class TranslationMode(Enum):
    """翻译模式枚举"""
    TITLE_ONLY = "title_only"
    CONTENT_ONLY = "content_only"
    BOTH = "both"

@dataclass
class NewsItem:
    """新闻项数据结构"""
    id: str
    title: str
    content: str
    source_language: str
    publish_time: Optional[str] = None
    author: Optional[str] = None
    category: Optional[str] = None
    url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class TranslationResult:
    """翻译结果数据结构"""
    original_item: NewsItem
    title_translated: Optional[str] = None
    content_translated: Optional[str] = None
    target_language: str
    translation_time: datetime
    ai_model: str
    confidence_score: Optional[float] = None
    processing_time: float
    error_message: Optional[str] = None

class NewsTranslatorPlugin:
    """新闻翻译插件主类"""
    
    def __init__(self):
        """初始化插件"""
        self.name = "NewsTranslator"
        self.version = "1.0.0"
        self.supported_languages = {
            "en": "English", "zh": "中文", "ja": "日本語", "ko": "한국어",
            "fr": "Français", "de": "Deutsch", "es": "Español", 
            "ru": "Русский", "ar": "العربية", "pt": "Português"
        }
        
        # 获取FlowData上下文
        self.context = flowdata.get_context()
        self.logger = self.context.get_logger()
        
        self.logger.info(f"初始化 {self.name} 插件 v{self.version}")
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """
        验证配置参数
        
        Args:
            config: 配置参数字典
            
        Returns:
            bool: 配置是否有效
        """
        required_fields = ['target_language', 'ai_model', 'translation_mode']
        for field in required_fields:
            if field not in config:
                self.logger.error(f"缺少必需的配置字段: {field}")
                return False
        
        # 验证目标语言
        if config['target_language'] not in self.supported_languages:
            self.logger.error(f"不支持的目标语言: {config['target_language']}")
            return False
        
        # 验证AI模型
        try:
            AIModel(config['ai_model'])
        except ValueError:
            self.logger.error(f"不支持的AI模型: {config['ai_model']}")
            return False
        
        # 验证翻译模式
        try:
            TranslationMode(config['translation_mode'])
        except ValueError:
            self.logger.error(f"不支持的翻译模式: {config['translation_mode']}")
            return False
        
        self.logger.info("配置验证通过")
        return True
    
    def parse_news_data(self, data: Union[List[Dict], str]) -> List[NewsItem]:
        """
        解析输入的新闻数据
        
        Args:
            data: 输入数据，可以是字典列表或JSON字符串
            
        Returns:
            List[NewsItem]: 解析后的新闻项列表
        """
        try:
            if isinstance(data, str):
                data = json.loads(data)
            
            if not isinstance(data, list):
                raise ValueError("输入数据必须是列表格式")
            
            news_items = []
            for item in data:
                if not isinstance(item, dict):
                    self.logger.warning(f"跳过无效的新闻项: {item}")
                    continue
                
                try:
                    news_item = NewsItem(
                        id=item.get('id', str(time.time())),
                        title=item.get('title', ''),
                        content=item.get('content', ''),
                        source_language=item.get('source_language', 'auto'),
                        publish_time=item.get('publish_time'),
                        author=item.get('author'),
                        category=item.get('category'),
                        url=item.get('url'),
                        metadata=item.get('metadata', {})
                    )
                    news_items.append(news_item)
                except Exception as e:
                    self.logger.warning(f"解析新闻项失败: {e}")
                    continue
            
            self.logger.info(f"成功解析 {len(news_items)} 条新闻")
            return news_items
            
        except Exception as e:
            self.logger.error(f"解析新闻数据失败: {e}")
            raise
    
    def create_translation_prompt(self, news_item: NewsItem, config: Dict[str, Any]) -> str:
        """
        创建翻译提示词
        
        Args:
            news_item: 新闻项
            config: 配置参数
            
        Returns:
            str: 翻译提示词
        """
        target_lang = self.supported_languages[config['target_language']]
        mode = config['translation_mode']
        
        # 使用自定义提示词或默认提示词
        if config.get('custom_prompt'):
            prompt = config['custom_prompt']
        else:
            prompt = f"""请将以下新闻内容翻译成{target_lang}，要求：
1. 保持原文的意思和语调
2. 使用自然流畅的{target_lang}表达
3. 保持专业性和准确性
4. 如果是HTML内容，保持标签结构
5. 只返回翻译结果，不要添加解释

"""
        
        # 根据翻译模式添加内容
        if mode in [TranslationMode.TITLE_ONLY, TranslationMode.BOTH]:
            prompt += f"标题：{news_item.title}\n"
        
        if mode in [TranslationMode.CONTENT_ONLY, TranslationMode.BOTH]:
            prompt += f"内容：{news_item.content}\n"
        
        return prompt
    
    async def translate_with_ai(self, text: str, config: Dict[str, Any]) -> str:
        """
        使用AI模型进行翻译
        
        Args:
            text: 要翻译的文本
            config: 配置参数
            
        Returns:
            str: 翻译后的文本
        """
        ai_model = config['ai_model']
        prompt = self.create_translation_prompt(text, config)
        
        try:
            # 根据AI模型选择不同的API
            if ai_model.startswith('openai'):
                return await self._translate_with_openai(prompt, config)
            elif ai_model == 'anthropic-claude':
                return await self._translate_with_anthropic(prompt, config)
            elif ai_model == 'google-gemini':
                return await self._translate_with_gemini(prompt, config)
            else:
                raise ValueError(f"不支持的AI模型: {ai_model}")
                
        except Exception as e:
            self.logger.error(f"AI翻译失败: {e}")
            raise
    
    async def _translate_with_openai(self, prompt: str, config: Dict[str, Any]) -> str:
        """使用OpenAI API翻译"""
        # 这里应该调用FlowData上下文中的AI服务
        # 假设context提供了AI调用接口
        response = await self.context.call_ai(
            model=config['ai_model'],
            prompt=prompt,
            temperature=config.get('advanced_settings', {}).get('temperature', 0.7),
            max_tokens=config.get('advanced_settings', {}).get('max_tokens', 2000)
        )
        return response['content']
    
    async def _translate_with_anthropic(self, prompt: str, config: Dict[str, Any]) -> str:
        """使用Anthropic Claude API翻译"""
        response = await self.context.call_ai(
            model='claude',
            prompt=prompt,
            temperature=config.get('advanced_settings', {}).get('temperature', 0.7),
            max_tokens=config.get('advanced_settings', {}).get('max_tokens', 2000)
        )
        return response['content']
    
    async def _translate_with_gemini(self, prompt: str, config: Dict[str, Any]) -> str:
        """使用Google Gemini API翻译"""
        response = await self.context.call_ai(
            model='gemini',
            prompt=prompt,
            temperature=config.get('advanced_settings', {}).get('temperature', 0.7),
            max_tokens=config.get('advanced_settings', {}).get('max_tokens', 2000)
        )
        return response['content']
    
    def translate_news(self, data: Union[List[Dict], str], config: Dict[str, Any]) -> Dict[str, Any]:
        """
        翻译新闻数据的主函数
        
        Args:
            data: 输入的新闻数据
            config: 配置参数
            
        Returns:
            Dict: 翻译结果，包含状态、数据和元信息
        """
        start_time = time.time()
        
        try:
            # 验证配置
            if not self.validate_config(config):
                return {
                    'success': False,
                    'error': '配置验证失败',
                    'data': None,
                    'metadata': {}
                }
            
            # 解析新闻数据
            news_items = self.parse_news_data(data)
            if not news_items:
                return {
                    'success': False,
                    'error': '没有有效的新闻数据',
                    'data': None,
                    'metadata': {}
                }
            
            # 获取批处理大小
            batch_size = config.get('batch_size', 10)
            max_retries = config.get('max_retries', 3)
            
            # 分批处理
            results = []
            total_items = len(news_items)
            
            for i in range(0, total_items, batch_size):
                batch = news_items[i:i + batch_size]
                self.logger.info(f"处理批次 {i//batch_size + 1}: {len(batch)} 条新闻")
                
                for news_item in batch:
                    result = self._translate_single_news(news_item, config, max_retries)
                    results.append(result)
                
                # 批次间延迟，避免API限流
                if i + batch_size < total_items:
                    time.sleep(1)
            
            # 计算处理时间
            processing_time = time.time() - start_time
            
            # 统计结果
            success_count = sum(1 for r in results if r.error_message is None)
            error_count = total_items - success_count
            
            # 构建元信息
            metadata = {
                'total_items': total_items,
                'success_count': success_count,
                'error_count': error_count,
                'success_rate': round((success_count / total_items) * 100, 2) if total_items > 0 else 0,
                'processing_time_seconds': round(processing_time, 3),
                'target_language': config['target_language'],
                'ai_model': config['ai_model'],
                'translation_mode': config['translation_mode'],
                'batch_size': batch_size,
                'timestamp': datetime.now().isoformat()
            }
            
            return {
                'success': True,
                'data': results,
                'metadata': metadata,
                'error': None
            }
            
        except Exception as e:
            error_msg = f"新闻翻译失败: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            return {
                'success': False,
                'error': error_msg,
                'data': None,
                'metadata': {
                    'timestamp': datetime.now().isoformat(),
                    'error_type': type(e).__name__
                }
            }
    
    def _translate_single_news(self, news_item: NewsItem, config: Dict[str, Any], max_retries: int) -> TranslationResult:
        """
        翻译单条新闻
        
        Args:
            news_item: 新闻项
            config: 配置参数
            max_retries: 最大重试次数
            
        Returns:
            TranslationResult: 翻译结果
        """
        start_time = time.time()
        retry_count = 0
        
        while retry_count <= max_retries:
            try:
                # 根据翻译模式决定翻译内容
                mode = config['translation_mode']
                title_translated = None
                content_translated = None
                
                if mode in [TranslationMode.TITLE_ONLY, TranslationMode.BOTH]:
                    title_translated = self._translate_text(news_item.title, config)
                
                if mode in [TranslationMode.CONTENT_ONLY, TranslationMode.BOTH]:
                    content_translated = self._translate_text(news_item.content, config)
                
                # 计算处理时间
                processing_time = time.time() - start_time
                
                return TranslationResult(
                    original_item=news_item,
                    title_translated=title_translated,
                    content_translated=content_translated,
                    target_language=config['target_language'],
                    translation_time=datetime.now(),
                    ai_model=config['ai_model'],
                    confidence_score=0.95,  # 假设的置信度
                    processing_time=processing_time,
                    error_message=None
                )
                
            except Exception as e:
                retry_count += 1
                self.logger.warning(f"翻译失败，重试 {retry_count}/{max_retries}: {e}")
                
                if retry_count > max_retries:
                    processing_time = time.time() - start_time
                    return TranslationResult(
                        original_item=news_item,
                        title_translated=None,
                        content_translated=None,
                        target_language=config['target_language'],
                        translation_time=datetime.now(),
                        ai_model=config['ai_model'],
                        confidence_score=None,
                        processing_time=processing_time,
                        error_message=str(e)
                    )
                
                # 重试前等待
                time.sleep(2 ** retry_count)
    
    def _translate_text(self, text: str, config: Dict[str, Any]) -> str:
        """
        翻译文本（同步版本，实际应该使用异步）
        
        Args:
            text: 要翻译的文本
            config: 配置参数
            
        Returns:
            str: 翻译后的文本
        """
        # 这里应该调用异步翻译方法
        # 为了演示，我们返回一个模拟的翻译结果
        target_lang = config['target_language']
        
        # 简单的模拟翻译（实际应该调用AI API）
        if target_lang == 'en':
            return f"[EN] {text}"
        elif target_lang == 'zh':
            return f"[中文] {text}"
        elif target_lang == 'ja':
            return f"[日本語] {text}"
        else:
            return f"[{target_lang.upper()}] {text}"

# 全局插件实例
plugin_instance = NewsTranslatorPlugin()

def translate_news(data: Union[List[Dict], str], config: Dict[str, Any]) -> Dict[str, Any]:
    """
    插件主函数，供FlowData调用
    
    Args:
        data: 输入数据
        config: 配置参数
        
    Returns:
        Dict: 翻译结果
    """
    return plugin_instance.translate_news(data, config)

def get_plugin_info() -> Dict[str, Any]:
    """
    获取插件信息
    
    Returns:
        Dict: 插件信息
    """
    return {
        'name': plugin_instance.name,
        'version': plugin_instance.version,
        'description': '新闻AI翻译插件，支持多语言翻译',
        'supported_languages': plugin_instance.supported_languages,
        'author': 'FlowData Team',
        'license': 'MIT'
    }

if __name__ == "__main__":
    # 测试代码
    print("=== 新闻翻译插件测试 ===")
    
    # 测试数据
    test_data = [
        {
            'id': '1',
            'title': '人工智能技术突破性进展',
            'content': '最新研究显示，AI技术在自然语言处理领域取得了重大突破...',
            'source_language': 'zh',
            'publish_time': '2024-01-15T10:00:00Z',
            'author': '科技记者',
            'category': '科技'
        },
        {
            'id': '2',
            'title': '全球气候变化报告发布',
            'content': '联合国发布最新气候变化报告，呼吁各国采取紧急行动...',
            'source_language': 'zh',
            'publish_time': '2024-01-15T11:00:00Z',
            'author': '环境记者',
            'category': '环境'
        }
    ]
    
    # 测试配置
    test_config = {
        'target_language': 'en',
        'ai_model': 'openai-gpt4',
        'translation_mode': 'both',
        'preserve_formatting': True,
        'batch_size': 2,
        'max_retries': 3,
        'advanced_settings': {
            'temperature': 0.7,
            'max_tokens': 2000,
            'concurrency_limit': 3
        }
    }
    
    print(f"测试数据: {json.dumps(test_data, indent=2, ensure_ascii=False)}")
    print(f"测试配置: {json.dumps(test_config, indent=2, ensure_ascii=False)}")
    print()
    
    # 执行测试
    try:
        result = translate_news(test_data, test_config)
        print("=== 测试结果 ===")
        print(f"成功: {result['success']}")
        if result['success']:
            print(f"翻译结果: {json.dumps(result['data'], indent=2, ensure_ascii=False)}")
            print(f"元信息: {json.dumps(result['metadata'], indent=2, ensure_ascii=False)}")
        else:
            print(f"错误: {result['error']}")
    except Exception as e:
        print(f"测试失败: {str(e)}")
    
    print()
    print("=== 插件信息 ===")
    plugin_info = get_plugin_info()
    print(json.dumps(plugin_info, indent=2, ensure_ascii=False))
