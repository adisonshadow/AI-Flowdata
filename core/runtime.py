import asyncio
import time
import traceback
from typing import Dict, Any, Optional, List, Callable
from concurrent.futures import ThreadPoolExecutor, TimeoutError
import logging
from .models.config import RuntimeConfig, SecurityConfig
from .utils.security import SecurityManager, SecurityError, CodeExecutionError
from .utils.logger import get_logger

logger = get_logger(__name__)

class PythonRuntime:
    """Python 运行时，提供安全的代码执行环境"""
    
    def __init__(self, config: RuntimeConfig, security_config: SecurityConfig):
        self.config = config
        self.security_config = security_config
        self.security_manager = SecurityManager(
            allowed_modules=security_config.allowed_modules,
            blocked_functions=security_config.blocked_functions
        )
        self.executor = ThreadPoolExecutor(max_workers=config.max_workers)
        self.active_tasks: Dict[str, asyncio.Task] = {}
        self.task_results: Dict[str, Any] = {}
        self.task_errors: Dict[str, Exception] = {}
        
        logger.info(f"Python 运行时初始化完成，最大工作进程数: {config.max_workers}")
    
    async def execute_plugin(
        self, 
        plugin_code: str, 
        inputs: Dict[str, Any], 
        config: Dict[str, Any],
        task_id: str
    ) -> Dict[str, Any]:
        """执行插件代码"""
        try:
            # 验证代码安全性
            if not self.security_manager.validate_code(plugin_code):
                raise SecurityError("插件代码未通过安全检查")
            
            # 创建执行环境
            execution_env = self._create_execution_environment(inputs, config)
            
            # 异步执行代码
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                self._execute_code_sync,
                plugin_code,
                execution_env,
                task_id
            )
            
            self.task_results[task_id] = result
            logger.info(f"任务 {task_id} 执行成功")
            return result
            
        except Exception as e:
            error_msg = f"任务 {task_id} 执行失败: {str(e)}"
            logger.error(error_msg)
            self.task_errors[task_id] = e
            raise
    
    def _create_execution_environment(self, inputs: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        """创建执行环境"""
        env = {
            'inputs': inputs,
            'config': config,
            'result': None,
            'error': None,
            'log': [],
            'start_time': time.time()
        }
        
        # 添加安全的函数和模块
        safe_globals = self.security_manager.create_restricted_globals()
        env.update(safe_globals)
        
        return env
    
    def _execute_code_sync(self, code: str, env: Dict[str, Any], task_id: str) -> Dict[str, Any]:
        """同步执行代码"""
        start_time = time.time()
        
        try:
            # 在安全环境中执行
            with self.security_manager.secure_environment():
                # 执行代码
                exec(code, env)
                
                # 获取结果
                result = env.get('result', None)
                execution_time = time.time() - start_time
                
                # 检查执行时间
                if execution_time > self.config.timeout:
                    raise TimeoutError(f"执行超时: {execution_time:.2f}秒 > {self.config.timeout}秒")
                
                return {
                    'success': True,
                    'result': result,
                    'execution_time': execution_time,
                    'logs': env.get('log', []),
                    'task_id': task_id
                }
                
        except TimeoutError:
            execution_time = time.time() - start_time
            return {
                'success': False,
                'error': '执行超时',
                'execution_time': execution_time,
                'task_id': task_id
            }
        except SecurityError as e:
            execution_time = time.time() - start_time
            return {
                'success': False,
                'error': f'安全错误: {str(e)}',
                'execution_time': execution_time,
                'task_id': task_id
            }
        except Exception as e:
            execution_time = time.time() - start_time
            return {
                'success': False,
                'error': f'执行错误: {str(e)}',
                'execution_time': execution_time,
                'task_id': task_id,
                'traceback': traceback.format_exc()
            }
    
    async def execute_with_timeout(
        self, 
        func: Callable, 
        *args, 
        timeout: Optional[float] = None,
        **kwargs
    ) -> Any:
        """带超时的异步执行"""
        timeout = timeout or self.config.timeout
        
        try:
            loop = asyncio.get_event_loop()
            result = await asyncio.wait_for(
                loop.run_in_executor(self.executor, func, *args),
                timeout=timeout
            )
            return result
        except asyncio.TimeoutError:
            raise TimeoutError(f"执行超时: {timeout}秒")
    
    def create_task(self, task_id: str, coro) -> asyncio.Task:
        """创建任务"""
        if task_id in self.active_tasks:
            logger.warning(f"任务 {task_id} 已存在，将被覆盖")
        
        task = asyncio.create_task(coro)
        self.active_tasks[task_id] = task
        return task
    
    def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            if not task.done():
                task.cancel()
                logger.info(f"任务 {task_id} 已取消")
                return True
        return False
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """获取任务状态"""
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            return {
                'task_id': task_id,
                'done': task.done(),
                'cancelled': task.cancelled(),
                'exception': str(task.exception()) if task.exception() else None,
                'result': self.task_results.get(task_id),
                'error': str(self.task_errors.get(task_id)) if task_id in self.task_errors else None
            }
        else:
            return {
                'task_id': task_id,
                'done': False,
                'cancelled': False,
                'exception': 'Task not found',
                'result': None,
                'error': 'Task not found'
            }
    
    def cleanup_task(self, task_id: str) -> None:
        """清理任务资源"""
        if task_id in self.active_tasks:
            del self.active_tasks[task_id]
        
        if task_id in self.task_results:
            del self.task_results[task_id]
        
        if task_id in self.task_errors:
            del self.task_errors[task_id]
    
    def get_runtime_info(self) -> Dict[str, Any]:
        """获取运行时信息"""
        return {
            'max_workers': self.config.max_workers,
            'active_tasks': len(self.active_tasks),
            'completed_tasks': len(self.task_results),
            'failed_tasks': len(self.task_errors),
            'memory_limit': self.config.memory_limit,
            'timeout': self.config.timeout,
            'sandbox_enabled': self.config.sandbox_enabled
        }
    
    def shutdown(self) -> None:
        """关闭运行时"""
        logger.info("正在关闭 Python 运行时...")
        
        # 取消所有活动任务
        for task_id, task in self.active_tasks.items():
            if not task.done():
                task.cancel()
                logger.info(f"任务 {task_id} 已取消")
        
        # 关闭线程池
        self.executor.shutdown(wait=True)
        
        # 清理资源
        self.active_tasks.clear()
        self.task_results.clear()
        self.task_errors.clear()
        
        logger.info("Python 运行时已关闭")

class RuntimeManager:
    """运行时管理器"""
    
    def __init__(self, config: RuntimeConfig, security_config: SecurityConfig):
        self.runtime = PythonRuntime(config, security_config)
        self.logger = get_logger(__name__)
    
    async def execute_plugin(self, plugin_code: str, inputs: Dict[str, Any], config: Dict[str, Any], task_id: str) -> Dict[str, Any]:
        """执行插件"""
        return await self.runtime.execute_plugin(plugin_code, inputs, config, task_id)
    
    def get_runtime_info(self) -> Dict[str, Any]:
        """获取运行时信息"""
        return self.runtime.get_runtime_info()
    
    def shutdown(self) -> None:
        """关闭运行时管理器"""
        self.runtime.shutdown()
