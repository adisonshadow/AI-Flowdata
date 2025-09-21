import os
import sys
import importlib
import importlib.util
from typing import Dict, List, Any, Optional, Set
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)

class SecurityManager:
    """安全管理器，负责插件执行的安全控制"""
    
    def __init__(self, allowed_modules: List[str], blocked_functions: List[str]):
        self.allowed_modules = set(allowed_modules)
        self.blocked_functions = set(blocked_functions)
        import builtins
        self.original_import = builtins.__import__
        self.original_open = builtins.open
        self.original_exec = builtins.exec
        self.original_eval = builtins.eval
        self.original_compile = builtins.compile
        self.original_input = builtins.input
        
        # 安全的模块白名单
        self.safe_modules = {
            'json', 'datetime', 'math', 're', 'collections', 
            'itertools', 'functools', 'operator', 'string',
            'random', 'hashlib', 'base64', 'urllib.parse'
        }
        
        # 安全的函数白名单
        self.safe_functions = {
            'len', 'str', 'int', 'float', 'bool', 'list', 'dict', 'set', 'tuple',
            'max', 'min', 'sum', 'abs', 'round', 'sorted', 'reversed', 'enumerate',
            'zip', 'filter', 'map', 'any', 'all', 'isinstance', 'issubclass'
        }
    
    def is_module_allowed(self, module_name: str) -> bool:
        """检查模块是否被允许"""
        # 检查是否是内置模块
        if module_name in self.safe_modules:
            return True
        
        # 检查是否在允许列表中
        if module_name in self.allowed_modules:
            return True
        
        # 检查是否是标准库的安全模块
        if module_name.startswith('_'):
            return False
        
        # 默认拒绝
        return False
    
    def is_function_allowed(self, func_name: str) -> bool:
        """检查函数是否被允许"""
        if func_name in self.blocked_functions:
            return False
        
        if func_name in self.safe_functions:
            return True
        
        # 默认拒绝
        return False
    
    def safe_import(self, name, globals=None, locals=None, fromlist=(), level=0):
        """安全的导入函数"""
        if not self.is_module_allowed(name):
            raise SecurityError(f"不允许导入模块: {name}")
        
        return self.original_import(name, globals, locals, fromlist, level)
    
    def safe_open(self, file, mode='r', buffering=-1, encoding=None, errors=None, newline=None, closefd=True, opener=None):
        """安全的文件打开函数"""
        raise SecurityError("文件操作被禁止")
    
    def safe_exec(self, source, globals=None, locals=None):
        """安全的执行函数"""
        raise SecurityError("动态代码执行被禁止")
    
    def safe_eval(self, expression, globals=None, locals=None):
        """安全的求值函数"""
        raise SecurityError("动态代码求值被禁止")
    
    def safe_compile(self, source, filename, mode, flags=0, dont_inherit=False, optimize=-1):
        """安全的编译函数"""
        raise SecurityError("代码编译被禁止")
    
    def safe_input(self, prompt=""):
        """安全的输入函数"""
        raise SecurityError("用户输入被禁止")
    
    @contextmanager
    def secure_environment(self):
        """创建安全执行环境"""
        import builtins
        # 保存原始函数
        original_builtins = {
            '__import__': builtins.__import__,
            'open': builtins.open,
            'exec': builtins.exec,
            'eval': builtins.eval,
            'compile': builtins.compile,
            'input': builtins.input
        }
        
        try:
            # 替换危险函数
            builtins.__import__ = self.safe_import
            builtins.open = self.safe_open
            builtins.exec = self.safe_exec
            builtins.eval = self.safe_eval
            builtins.compile = self.safe_compile
            builtins.input = self.safe_input
            
            # 限制模块导入
            sys.modules = self.create_safe_modules_dict()
            
            yield
            
        finally:
            # 恢复原始函数
            for name, func in original_builtins.items():
                setattr(builtins, name, func)
            sys.modules = sys.modules.copy()
    
    def create_safe_modules_dict(self) -> Dict[str, Any]:
        """创建安全的模块字典"""
        safe_modules = {}
        
        # 只保留安全的模块
        for module_name in sys.modules:
            if self.is_module_allowed(module_name):
                safe_modules[module_name] = sys.modules[module_name]
        
        return safe_modules
    
    def validate_code(self, code: str) -> bool:
        """验证代码安全性"""
        try:
            # 检查是否包含危险函数调用
            for func in self.blocked_functions:
                if func in code:
                    logger.warning(f"代码包含被禁止的函数: {func}")
                    return False
            
            # 检查是否包含危险模块导入
            import_lines = [line.strip() for line in code.split('\n') if line.strip().startswith(('import ', 'from '))]
            for import_line in import_lines:
                if import_line.startswith('import '):
                    module = import_line.split('import ')[1].split(' as ')[0].strip()
                else:
                    module = import_line.split('from ')[1].split(' import ')[0].strip()
                
                if not self.is_module_allowed(module):
                    logger.warning(f"代码尝试导入被禁止的模块: {module}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"代码验证失败: {str(e)}")
            return False
    
    def create_restricted_globals(self) -> Dict[str, Any]:
        """创建受限的全局变量字典"""
        restricted_globals = {}
        
        import builtins
        # 添加安全的函数
        for func_name in self.safe_functions:
            if hasattr(builtins, func_name):
                restricted_globals[func_name] = getattr(builtins, func_name)
        
        # 添加安全的模块
        for module_name in self.safe_modules:
            if module_name in sys.modules:
                restricted_globals[module_name] = sys.modules[module_name]
        
        return restricted_globals

class SecurityError(Exception):
    """安全相关异常"""
    pass

class CodeExecutionError(Exception):
    """代码执行异常"""
    pass

def create_secure_executor(allowed_modules: List[str], blocked_functions: List[str]):
    """创建安全执行器"""
    security_manager = SecurityManager(allowed_modules, blocked_functions)
    
    def secure_execute(code: str, globals_dict: Optional[Dict[str, Any]] = None, locals_dict: Optional[Dict[str, Any]] = None):
        """安全执行代码"""
        if not security_manager.validate_code(code):
            raise SecurityError("代码未通过安全检查")
        
        if globals_dict is None:
            globals_dict = security_manager.create_restricted_globals()
        
        if locals_dict is None:
            locals_dict = {}
        
        with security_manager.secure_environment():
            try:
                exec(code, globals_dict, locals_dict)
                return globals_dict, locals_dict
            except Exception as e:
                raise CodeExecutionError(f"代码执行失败: {str(e)}")
    
    return secure_execute
