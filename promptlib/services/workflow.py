from typing import List, Dict, Any
from uuid import UUID, uuid4
from pydantic import BaseModel, Field
from promptlib.core.models.prompt import Prompt
from promptlib.services.execution import ExecutionEngine

class WorkflowStep(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    prompt_id: UUID
    input_mapping: Dict[str, str] = Field(default_factory=dict) # map workflow inputs to prompt vars
    output_key: Optional[str] = None # where to store the result in workflow context

class Workflow(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    steps: List[WorkflowStep] = Field(default_factory=list)

class WorkflowEngine:
    def __init__(self, storage, execution_engine: ExecutionEngine):
        self.storage = storage
        self.execution_engine = execution_engine

    def execute(self, workflow: Workflow, initial_context: Dict[str, Any]) -> Dict[str, Any]:
        context = initial_context.copy()
        results = {}
        
        for step in workflow.steps:
            prompt = self.storage.get(step.prompt_id)
            if not prompt:
                raise ValueError(f"Prompt {step.prompt_id} not found in workflow {workflow.name}")
            
            # Map context to prompt variables
            step_vars = {}
            for prompt_var, context_key in step.input_mapping.items():
                step_vars[prompt_var] = context.get(context_key)
            
            # Render prompt
            rendered = self.execution_engine.render(prompt, step_vars)
            
            # Store result if output_key is defined
            if step.output_key:
                context[step.output_key] = rendered
                results[step.output_key] = rendered
                
        return results
