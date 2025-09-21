import os
import json
import yaml
import importlib
import importlib.util
from typing import Dict, List, Optional, Any
from pathlib import Path
from .models.plugin import Plugin, PluginMetadata, PluginType, PluginStatus
from .utils.logger import get_logger

logger = get_logger(__name__)

class PluginManager:
    """插件管理器"""
    
    def __init__(self, plugins_path: str, max_instances: int = 50):
        self.plugins_path = Path(plugins_path)
        self.max_instances = max_instances
        self.plugins: Dict[str, Plugin] = {}
        self.plugin_instances: Dict[str, List[Any]] = {}
        self.plugin_modules: Dict[str, Any] = {}
        
        logger.info(f"插件管理器初始化完成，插件路径: {plugins_path}")
    
    def discover_plugins(self) -> List[Plugin]:
        """发现插件"""
        discovered_plugins = []
        
        if not self.plugins_path.exists():
            logger.warning(f"插件路径不存在: {self.plugins_path}")
            return discovered_plugins
        
        try:
            for plugin_dir in self.plugins_path.iterdir():
                if plugin_dir.is_dir() and not plugin_dir.name.startswith('.'):
                    plugin = self._discover_plugin(plugin_dir)
                    if plugin:
                        discovered_plugins.append(plugin)
                        self.plugins[plugin.metadata.name] = plugin
            
            logger.info(f"插件发现完成，共发现 {len(discovered_plugins)} 个插件")
            return discovered_plugins
            
        except Exception as e:
            logger.error(f"插件发现失败: {str(e)}")
            return []
    
    def _discover_plugin(self, plugin_dir: Path) -> Optional[Plugin]:
        """发现单个插件"""
        try:
            metadata_file = None
            for ext in ['.json', '.yaml', '.yml']:
                potential_file = plugin_dir / f"plugin{ext}"
                if potential_file.exists():
                    metadata_file = potential_file
                    break
            
            if not metadata_file:
                return None
            
            metadata = self._load_plugin_metadata(metadata_file)
            if not metadata:
                return None
            
            plugin = Plugin(
                metadata=metadata,
                path=str(plugin_dir),
                status=PluginStatus.DISCOVERED
            )
            
            return plugin
            
        except Exception as e:
            logger.error(f"发现插件 {plugin_dir.name} 失败: {str(e)}")
            return None
    
    def _load_plugin_metadata(self, metadata_file: Path) -> Optional[PluginMetadata]:
        """加载插件元数据"""
        try:
            with open(metadata_file, 'r', encoding='utf-8') as f:
                if metadata_file.suffix == '.json':
                    data = json.load(f)
                else:
                    data = yaml.safe_load(f)
                
                if 'plugin' in data:
                    plugin_data = data['plugin']
                else:
                    plugin_data = data
                
                required_fields = ['name', 'version', 'type']
                for field in required_fields:
                    if field not in plugin_data:
                        logger.error(f"插件元数据缺少必需字段: {field}")
                        return None
                
                metadata = PluginMetadata(**plugin_data)
                return metadata
                
        except Exception as e:
            logger.error(f"加载插件元数据失败: {str(e)}")
            return None
    
    def load_plugin(self, plugin_name: str) -> bool:
        """加载插件"""
        if plugin_name not in self.plugins:
            logger.error(f"插件 {plugin_name} 不存在")
            return False
        
        plugin = self.plugins[plugin_name]
        
        try:
            if plugin.metadata.type == PluginType.LOCAL_PACKAGE:
                success = self._load_local_package_plugin(plugin)
            elif plugin.metadata.type == PluginType.LOCAL_STANDALONE:
                success = self._load_local_standalone_plugin(plugin)
            else:
                logger.warning(f"不支持的插件类型: {plugin.metadata.type}")
                return False
            
            if success:
                plugin.status = PluginStatus.LOADED
                plugin.loaded_at = str(importlib.util.find_spec('datetime').__import__('datetime').datetime.now())
                logger.info(f"插件 {plugin_name} 加载成功")
                return True
            else:
                plugin.status = PluginStatus.ERROR
                return False
                
        except Exception as e:
            plugin.status = PluginStatus.ERROR
            plugin.error_message = str(e)
            logger.error(f"插件 {plugin_name} 加载失败: {str(e)}")
            return False
    
    def _load_local_package_plugin(self, plugin: Plugin) -> bool:
        """加载本地包插件"""
        try:
            plugin_path = Path(plugin.path)
            entry_point = plugin.metadata.entry_point or "main.py"
            main_file = plugin_path / entry_point
            
            if not main_file.exists():
                logger.error(f"插件入口点文件不存在: {main_file}")
                return False
            
            spec = importlib.util.spec_from_file_location(
                f"plugin_{plugin.metadata.name}",
                main_file
            )
            
            if not spec or not spec.loader:
                logger.error(f"无法创建模块规范: {plugin.metadata.name}")
                return False
            
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            plugin_class = None
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    hasattr(attr, 'execute') and 
                    callable(getattr(attr, 'execute'))):
                    plugin_class = attr
                    break
            
            if not plugin_class:
                logger.error(f"插件 {plugin.metadata.name} 中未找到插件类")
                return False
            
            self.plugin_modules[plugin.metadata.name] = {
                'module': module,
                'class': plugin_class
            }
            
            logger.info(f"本地包插件 {plugin.metadata.name} 加载成功")
            return True
            
        except Exception as e:
            logger.error(f"加载本地包插件 {plugin.metadata.name} 失败: {str(e)}")
            return False
    
    def _load_local_standalone_plugin(self, plugin: Plugin) -> bool:
        """加载本地独立插件"""
        try:
            plugin_path = Path(plugin.path)
            main_file = plugin_path / "main.py"
            
            if not main_file.exists():
                logger.error(f"插件主文件不存在: {main_file}")
                return False
            
            with open(main_file, 'r', encoding='utf-8') as f:
                plugin_code = f.read()
            
            self.plugin_modules[plugin.metadata.name] = {
                'code': plugin_code,
                'type': 'standalone'
            }
            
            logger.info(f"本地独立插件 {plugin.metadata.name} 加载成功")
            return True
            
        except Exception as e:
            logger.error(f"加载本地独立插件 {plugin.metadata.name} 失败: {str(e)}")
            return False
    
    def get_plugin(self, plugin_name: str) -> Optional[Plugin]:
        """获取插件"""
        return self.plugins.get(plugin_name)
    
    def list_plugins(self) -> List[Plugin]:
        """列出所有插件"""
        return list(self.plugins.values())
    
    def get_plugin_status(self, plugin_name: str) -> Optional[PluginStatus]:
        """获取插件状态"""
        plugin = self.plugins.get(plugin_name)
        return plugin.status if plugin else None
