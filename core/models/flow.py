from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from enum import Enum
import uuid

class NodeType(str, Enum):
    COLLECTOR = "collector"
    PROCESSOR = "processor"
    STORAGE = "storage"
    CUSTOM = "custom"

class FlowStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class FlowNode(BaseModel):
    id: str = Field(description="节点唯一标识")
    name: str = Field(description="节点名称")
    plugin_name: str = Field(description="插件名称")
    node_type: NodeType = Field(default=NodeType.CUSTOM, description="节点类型")
    config: Dict[str, Any] = Field(default_factory=dict, description="节点配置")
    inputs: List[str] = Field(default_factory=list, description="输入节点列表")
    outputs: List[str] = Field(default_factory=list, description="输出节点列表")
    position: Optional[Dict[str, int]] = Field(default=None, description="节点位置")
    
    @validator('id')
    def validate_id(cls, v):
        if not v:
            return str(uuid.uuid4())
        return v

class FlowConfig(BaseModel):
    name: str = Field(description="流程图名称")
    description: Optional[str] = Field(default=None, description="流程图描述")
    version: str = Field(default="1.0.0", description="版本号")
    author: Optional[str] = Field(default=None, description="作者")
    tags: List[str] = Field(default_factory=list, description="标签")
    timeout: Optional[int] = Field(default=None, description="超时时间")
    retry_policy: Optional[Dict[str, Any]] = Field(default=None, description="重试策略")

class Flow(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="流程图唯一标识")
    config: FlowConfig = Field(description="流程图配置")
    nodes: List[FlowNode] = Field(description="节点列表")
    edges: List[Dict[str, str]] = Field(default_factory=list, description="边列表")
    status: FlowStatus = Field(default=FlowStatus.PENDING, description="流程图状态")
    created_at: Optional[str] = Field(default=None, description="创建时间")
    updated_at: Optional[str] = Field(default=None, description="更新时间")
    execution_history: List[Dict[str, Any]] = Field(default_factory=list, description="执行历史")
    
    @validator('edges', pre=True, always=True)
    def generate_edges(cls, v, values):
        if v:
            return v
        
        # 自动生成边
        edges = []
        for node in values.get('nodes', []):
            for input_node in node.inputs:
                edges.append({
                    "from": input_node,
                    "to": node.id
                })
        return edges
    
    def get_node_by_id(self, node_id: str) -> Optional[FlowNode]:
        """根据ID获取节点"""
        for node in self.nodes:
            if node.id == node_id:
                return node
        return None
    
    def get_dependencies(self, node_id: str) -> List[str]:
        """获取节点的依赖节点"""
        node = self.get_node_by_id(node_id)
        if node:
            return node.inputs
        return []
    
    def get_dependents(self, node_id: str) -> List[str]:
        """获取依赖该节点的节点"""
        dependents = []
        for node in self.nodes:
            if node_id in node.inputs:
                dependents.append(node.id)
        return dependents
    
    def validate_dag(self) -> bool:
        """验证是否为有效的DAG"""
        try:
            # 检查是否有循环依赖
            visited = set()
            rec_stack = set()
            
            def has_cycle(node_id):
                if node_id in rec_stack:
                    return True
                if node_id in visited:
                    return False
                
                visited.add(node_id)
                rec_stack.add(node_id)
                
                for dependent in self.get_dependents(node_id):
                    if has_cycle(dependent):
                        return True
                
                rec_stack.remove(node_id)
                return False
            
            for node in self.nodes:
                if has_cycle(node.id):
                    return False
            
            return True
        except Exception:
            return False
    
    def get_execution_order(self) -> List[str]:
        """获取拓扑排序后的执行顺序"""
        if not self.validate_dag():
            raise ValueError("流程图包含循环依赖")
        
        # Kahn 算法
        in_degree = {node.id: 0 for node in self.nodes}
        for node in self.nodes:
            for input_node in node.inputs:
                if input_node in in_degree:
                    in_degree[input_node] += 1
        
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        result = []
        
        while queue:
            current = queue.pop(0)
            result.append(current)
            
            for dependent in self.get_dependents(current):
                in_degree[dependent] -= 1
                if in_degree[dependent] == 0:
                    queue.append(dependent)
        
        return result
