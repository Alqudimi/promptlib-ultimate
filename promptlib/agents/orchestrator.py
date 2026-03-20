from typing import List, Dict, Any, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field
from enum import Enum
from promptlib.utils.logging import logger

class AgentRole(str, Enum):
    EXECUTOR = "executor"
    OPTIMIZER = "optimizer"
    ANALYZER = "analyzer"
    WORKFLOW = "workflow"

class Agent(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    role: AgentRole
    capabilities: List[str] = Field(default_factory=list)
    assigned_prompts: List[UUID] = Field(default_factory=list)
    execution_history: List[Dict[str, Any]] = Field(default_factory=list)

class AgentOrchestrator:
    def __init__(self, storage):
        self.storage = storage
        self.agents: Dict[UUID, Agent] = {}
        self._load_agents()

    def _load_agents(self):
        # In a real system, this would load from storage
        # For now, we initialize some default agents
        default_agents = [
            Agent(name="Main Executor", role=AgentRole.EXECUTOR, capabilities=["render", "execute"]),
            Agent(name="Prompt Optimizer", role=AgentRole.OPTIMIZER, capabilities=["lint", "optimize"]),
            Agent(name="Data Analyzer", role=AgentRole.ANALYZER, capabilities=["stats", "usage_analysis"])
        ]
        for agent in default_agents:
            self.agents[agent.id] = agent

    def get_agent(self, agent_id: UUID) -> Optional[Agent]:
        return self.agents.get(agent_id)

    def list_agents(self) -> List[Agent]:
        return list(self.agents.values())

    def run_agent(self, agent_id: UUID, task: str, data: Dict[str, Any]) -> Dict[str, Any]:
        agent = self.get_agent(agent_id)
        if not agent:
            raise ValueError(f"Agent {agent_id} not found")
        
        logger.info(f"Agent {agent.name} ({agent.role}) running task: {task}")
        
        # Simulated execution logic based on role
        result = {"status": "success", "agent_id": str(agent_id), "task": task}
        
        if agent.role == AgentRole.EXECUTOR:
            result["output"] = f"Executed task: {task} with data: {data}"
        elif agent.role == AgentRole.OPTIMIZER:
            result["output"] = f"Optimized content for task: {task}"
            
        agent.execution_history.append(result)
        return result
