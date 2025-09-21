import asyncio
import time
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from .models.flow import Flow, FlowNode, FlowStatus
from .utils.logger import get_logger

logger = get_logger(__name__)

class Task:
    """任务对象"""
    
    def __init__(self, task_id: str, node_id: str, flow_id: str, plugin_name: str, 
                 inputs: Dict[str, Any], config: Dict[str, Any]):
        self.task_id = task_id
        self.node_id = node_id
        self.flow_id = flow_id
        self.plugin_name = plugin_name
        self.inputs = inputs
        self.config = config
        self.status = "pending"
        self.created_at = datetime.now()
        self.started_at = None
        self.completed_at = None
        self.result = None
        self.error = None
        self.retry_count = 0

class Scheduler:
    """DAG 调度器"""
    
    def __init__(self, max_concurrent: int = 1, queue_size: int = 1000):
        self.max_concurrent = max_concurrent
        self.queue_size = queue_size
        self.task_queue = asyncio.Queue(maxsize=queue_size)
        self.running_tasks: Dict[str, Task] = {}
        self.completed_tasks: Dict[str, Task] = {}
        self.failed_tasks: Dict[str, Task] = {}
        self.flow_status: Dict[str, Dict[str, Any]] = {}
        self.execution_queues: Dict[str, asyncio.Queue] = {}
        
        logger.info(f"调度器初始化完成，最大并发数: {max_concurrent}")
    
    async def schedule_flow(self, flow: Flow, inputs: Dict[str, Any] = None) -> str:
        """调度流程图执行"""
        try:
            # 获取执行顺序
            execution_order = flow.get_execution_order()
            
            # 创建执行队列
            execution_id = f"{flow.id}_{int(time.time())}"
            execution_queue = asyncio.Queue()
            self.execution_queues[execution_id] = execution_queue
            
            # 初始化流程状态
            self.flow_status[execution_id] = {
                "flow_id": flow.id,
                "status": "running",
                "current_node": None,
                "completed_nodes": [],
                "failed_nodes": [],
                "start_time": datetime.now().isoformat()
            }
            
            # 创建任务
            for node_id in execution_order:
                node = flow.get_node_by_id(node_id)
                if node:
                    task = Task(
                        task_id=f"{execution_id}_{node_id}",
                        node_id=node_id,
                        flow_id=flow.id,
                        plugin_name=node.plugin_name,
                        inputs=inputs or {},
                        config=node.config
                    )
                    
                    await execution_queue.put(task)
            
            logger.info(f"流程图 {flow.id} 调度完成，执行ID: {execution_id}")
            return execution_id
            
        except Exception as e:
            logger.error(f"调度流程图失败: {str(e)}")
            raise
    
    async def start_execution(self, execution_id: str, plugin_executor: Callable) -> None:
        """开始执行"""
        if execution_id not in self.execution_queues:
            logger.error(f"执行队列 {execution_id} 不存在")
            return
        
        execution_queue = self.execution_queues[execution_id]
        
        try:
            while not execution_queue.empty():
                # 检查并发限制
                while len(self.running_tasks) >= self.max_concurrent:
                    await asyncio.sleep(0.1)
                
                # 获取任务
                task = await execution_queue.get()
                
                # 检查依赖是否完成
                if not self._check_dependencies(task, execution_id):
                    # 重新放回队列
                    await execution_queue.put(task)
                    await asyncio.sleep(0.1)
                    continue
                
                # 启动任务
                asyncio.create_task(self._execute_task(task, execution_id, plugin_executor))
                
        except Exception as e:
            logger.error(f"执行 {execution_id} 失败: {str(e)}")
    
    def _check_dependencies(self, task: Task, execution_id: str) -> bool:
        """检查任务依赖"""
        if execution_id not in self.flow_status:
            return False
        
        flow_status = self.flow_status[execution_id]
        completed_nodes = flow_status["completed_nodes"]
        
        # 这里需要根据流程图的实际依赖关系检查
        # 简化实现：假设所有依赖都已完成
        return True
    
    async def _execute_task(self, task: Task, execution_id: str, plugin_executor: Callable) -> None:
        """执行任务"""
        try:
            # 更新任务状态
            task.status = "running"
            task.started_at = datetime.now()
            self.running_tasks[task.task_id] = task
            
            # 更新流程状态
            if execution_id in self.flow_status:
                self.flow_status[execution_id]["current_node"] = task.node_id
            
            logger.info(f"开始执行任务 {task.task_id}")
            
            # 执行插件
            result = await plugin_executor(
                task.plugin_name,
                task.inputs,
                task.config,
                task.task_id
            )
            
            # 任务完成
            task.status = "completed"
            task.completed_at = datetime.now()
            task.result = result
            
            # 移动到完成队列
            self.completed_tasks[task.task_id] = task
            del self.running_tasks[task.task_id]
            
            # 更新流程状态
            if execution_id in self.flow_status:
                self.flow_status[execution_id]["completed_nodes"].append(task.node_id)
            
            logger.info(f"任务 {task.task_id} 执行完成")
            
        except Exception as e:
            # 任务失败
            task.status = "failed"
            task.completed_at = datetime.now()
            task.error = str(e)
            
            # 移动到失败队列
            self.failed_tasks[task.task_id] = task
            if task.task_id in self.running_tasks:
                del self.running_tasks[task.task_id]
            
            # 更新流程状态
            if execution_id in self.flow_status:
                self.flow_status[execution_id]["failed_nodes"].append(task.node_id)
            
            logger.error(f"任务 {task.task_id} 执行失败: {str(e)}")
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务状态"""
        # 检查运行中的任务
        if task_id in self.running_tasks:
            task = self.running_tasks[task_id]
            return {
                "task_id": task_id,
                "status": task.status,
                "started_at": task.started_at.isoformat() if task.started_at else None,
                "node_id": task.node_id,
                "flow_id": task.flow_id
            }
        
        # 检查已完成的任务
        if task_id in self.completed_tasks:
            task = self.completed_tasks[task_id]
            return {
                "task_id": task_id,
                "status": task.status,
                "started_at": task.started_at.isoformat() if task.started_at else None,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                "result": task.result,
                "node_id": task.node_id,
                "flow_id": task.flow_id
            }
        
        # 检查失败的任务
        if task_id in self.failed_tasks:
            task = self.failed_tasks[task_id]
            return {
                "task_id": task_id,
                "status": task.status,
                "started_at": task.started_at.isoformat() if task.started_at else None,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                "error": task.error,
                "node_id": task.node_id,
                "flow_id": task.flow_id
            }
        
        return None
    
    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """获取执行状态"""
        if execution_id not in self.flow_status:
            return None
        
        flow_status = self.flow_status[execution_id]
        
        # 统计任务状态
        total_tasks = len(self.completed_tasks) + len(self.failed_tasks) + len(self.running_tasks)
        completed_tasks = len(self.completed_tasks)
        failed_tasks = len(self.failed_tasks)
        running_tasks = len(self.running_tasks)
        
        return {
            "execution_id": execution_id,
            "flow_id": flow_status["flow_id"],
            "status": flow_status["status"],
            "start_time": flow_status["start_time"],
            "current_node": flow_status["current_node"],
            "completed_nodes": flow_status["completed_nodes"],
            "failed_nodes": flow_status["failed_nodes"],
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
            "running_tasks": running_tasks
        }
    
    def get_scheduler_info(self) -> Dict[str, Any]:
        """获取调度器信息"""
        return {
            "max_concurrent": self.max_concurrent,
            "queue_size": self.queue_size,
            "running_tasks": len(self.running_tasks),
            "completed_tasks": len(self.completed_tasks),
            "failed_tasks": len(self.failed_tasks),
            "active_executions": len(self.execution_queues),
            "total_tasks": len(self.running_tasks) + len(self.completed_tasks) + len(self.failed_tasks)
        }
    
    def cancel_execution(self, execution_id: str) -> bool:
        """取消执行"""
        if execution_id not in self.execution_queues:
            return False
        
        try:
            # 取消所有相关任务
            cancelled_tasks = []
            for task_id, task in self.running_tasks.items():
                if task.flow_id in execution_id:
                    cancelled_tasks.append(task_id)
            
            for task_id in cancelled_tasks:
                del self.running_tasks[task_id]
            
            # 清理执行队列
            del self.execution_queues[execution_id]
            
            # 更新流程状态
            if execution_id in self.flow_status:
                self.flow_status[execution_id]["status"] = "cancelled"
            
            logger.info(f"执行 {execution_id} 已取消")
            return True
            
        except Exception as e:
            logger.error(f"取消执行 {execution_id} 失败: {str(e)}")
            return False
