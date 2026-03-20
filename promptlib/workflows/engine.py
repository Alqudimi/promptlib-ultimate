from typing import List, Dict, Any, Optional, Callable
from uuid import UUID, uuid4
from pydantic import BaseModel, Field
from promptlib.services.execution import ExecutionEngine
from promptlib.utils.logging import logger

class WorkflowNode(BaseModel):
    id: str
    prompt_id: UUID
    input_mapping: Dict[str, str] = Field(default_factory=dict)
    output_key: Optional[str] = None
    condition: Optional[str] = None # simple eval string

class WorkflowGraph(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    nodes: List[WorkflowNode] = Field(default_factory=list)
    edges: List[tuple[str, str]] = Field(default_factory=list) # (from_node_id, to_node_id)

class AdvancedWorkflowEngine:
    def __init__(self, storage, execution_engine: ExecutionEngine):
        self.storage = storage
        self.execution_engine = execution_engine

    def execute_graph(self, graph: WorkflowGraph, initial_context: Dict[str, Any]) -> Dict[str, Any]:
        context = initial_context.copy()
        logger.info(f"Executing workflow graph: {graph.name}")
        
        # Simple sequential execution for now, honoring nodes in order
        # In a real graph system, we'd traverse the edges.
        for node in graph.nodes:
            # Check condition if present
            if node.condition:
                try:
                    # Provide 'context' in the evaluation environment
                    if not eval(node.condition, {"context": context, "len": len}, {}):
                        logger.info(f"Skipping node {node.id} due to condition: {node.condition}")
                        continue
                except Exception as e:
                    logger.error(f"Error evaluating condition {node.condition}: {e}")
                    continue
            
            prompt = self.storage.get(node.prompt_id)
            if not prompt:
                raise ValueError(f"Prompt {node.prompt_id} not found for node {node.id}")
            
            # Prepare inputs
            step_vars = {}
            for prompt_var, context_key in node.input_mapping.items():
                step_vars[prompt_var] = context.get(context_key)
            
            # Execute
            logger.info(f"Executing node: {node.id} (Prompt: {prompt.name})")
            rendered = self.execution_engine.render(prompt, step_vars)
            
            # Store output
            if node.output_key:
                context[node.output_key] = rendered
                
        return context
