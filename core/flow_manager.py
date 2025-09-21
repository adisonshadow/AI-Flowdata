import yaml
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from .models.flow import Flow, FlowNode, FlowConfig, FlowStatus
from .utils.logger import get_logger

logger = get_logger(__name__)

class FlowManager:
    """流程图管理器"""
    
    def __init__(self):
        self.flows: Dict[str, Flow] = {}
        self.flow_executions: Dict[str, Dict[str, Any]] = {}
        logger.info("流程图管理器初始化完成")
    
    def register_flow(self, flow_definition: Dict[str, Any]) -> str:
        """注册流程图"""
        try:
            if 'flow' in flow_definition:
                flow_data = flow_definition['flow']
            else:
                flow_data = flow_definition
            
            flow = Flow(**flow_data)
            
            if not flow.validate_dag():
                raise ValueError("流程图包含循环依赖")
            
            flow.created_at = datetime.now().isoformat()
            flow.updated_at = flow.created_at
            
            self.flows[flow.id] = flow
            
            logger.info(f"流程图 {flow.config.name} (ID: {flow.id}) 注册成功")
            return flow.id
            
        except Exception as e:
            logger.error(f"注册流程图失败: {str(e)}")
            raise
    
    def load_flow_from_file(self, file_path: str) -> str:
        """从文件加载流程图"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                if file_path.endswith('.yaml') or file_path.endswith('.yml'):
                    flow_definition = yaml.safe_load(f)
                elif file_path.endswith('.json'):
                    flow_definition = json.load(f)
                else:
                    raise ValueError("不支持的文件格式，仅支持 YAML 和 JSON")
                
                return self.register_flow(flow_definition)
                
        except Exception as e:
            logger.error(f"从文件加载流程图失败: {str(e)}")
            raise
    
    def get_flow(self, flow_id: str) -> Optional[Flow]:
        """获取流程图"""
        return self.flows.get(flow_id)
    
    def list_flows(self) -> List[Flow]:
        """列出所有流程图"""
        return list(self.flows.values())
    
    def validate_flow(self, flow_id: str) -> Dict[str, Any]:
        """验证流程图"""
        if flow_id not in self.flows:
            return {"valid": False, "error": "流程图不存在"}
        
        flow = self.flows[flow_id]
        
        try:
            is_dag_valid = flow.validate_dag()
            node_validation = self._validate_nodes(flow)
            dependency_validation = self._validate_dependencies(flow)
            
            validation_result = {
                "valid": is_dag_valid and node_validation["valid"] and dependency_validation["valid"],
                "dag_valid": is_dag_valid,
                "nodes_valid": node_validation["valid"],
                "dependencies_valid": dependency_validation["valid"],
                "errors": []
            }
            
            if not is_dag_valid:
                validation_result["errors"].append("流程图包含循环依赖")
            
            validation_result["errors"].extend(node_validation.get("errors", []))
            validation_result["errors"].extend(dependency_validation.get("errors", []))
            
            return validation_result
            
        except Exception as e:
            return {"valid": False, "error": f"验证失败: {str(e)}"}
    
    def _validate_nodes(self, flow: Flow) -> Dict[str, Any]:
        """验证节点"""
        errors = []
        
        for node in flow.nodes:
            if len([n for n in flow.nodes if n.id == node.id]) > 1:
                errors.append(f"节点 ID 重复: {node.id}")
            
            if not node.name:
                errors.append(f"节点 {node.id} 缺少名称")
            
            if not node.plugin_name:
                errors.append(f"节点 {node.id} 缺少插件名称")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    def _validate_dependencies(self, flow: Flow) -> Dict[str, Any]:
        """验证依赖关系"""
        errors = []
        
        for node in flow.nodes:
            for input_node_id in node.inputs:
                if not flow.get_node_by_id(input_node_id):
                    errors.append(f"节点 {node.id} 引用了不存在的输入节点: {input_node_id}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    def get_execution_order(self, flow_id: str) -> List[str]:
        """获取执行顺序"""
        if flow_id not in self.flows:
            raise ValueError("流程图不存在")
        
        flow = self.flows[flow_id]
        return flow.get_execution_order()
    
    def start_flow_execution(self, flow_id: str, inputs: Dict[str, Any] = None) -> str:
        """开始流程图执行"""
        if flow_id not in self.flows:
            raise ValueError("流程图不存在")
        
        flow = self.flows[flow_id]
        
        if flow.status == FlowStatus.RUNNING:
            raise ValueError("流程图正在执行中")
        
        validation = self.validate_flow(flow_id)
        if not validation["valid"]:
            errors = ", ".join(validation["errors"])
            raise ValueError(f"流程图验证失败: {errors}")
        
        flow.status = FlowStatus.RUNNING
        
        execution_id = f"{flow_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.flow_executions[execution_id] = {
            "flow_id": flow_id,
            "start_time": datetime.now().isoformat(),
            "status": "running",
            "inputs": inputs or {},
            "node_results": {},
            "errors": []
        }
        
        logger.info(f"流程图 {flow_id} 执行开始，执行ID: {execution_id}")
        return execution_id
    
    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """获取执行状态"""
        return self.flow_executions.get(execution_id)
    
    def get_flow_info(self) -> Dict[str, Any]:
        """获取流程图信息"""
        return {
            "total_flows": len(self.flows),
            "running_flows": len([f for f in self.flows.values() if f.status == FlowStatus.RUNNING]),
            "completed_flows": len([f for f in self.flows.values() if f.status == FlowStatus.COMPLETED]),
            "failed_flows": len([f for f in self.flows.values() if f.status == FlowStatus.FAILED]),
            "total_executions": len(self.flow_executions)
        }
