from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime
import hashlib
from promptlib.core.models.prompt import Prompt
from promptlib.storage.sqlite_storage import SQLiteStorage
from promptlib.services.execution import ExecutionEngine
from promptlib.embeddings.engine import EmbeddingEngine
from promptlib.vector_index.manager import VectorIndexManager
from promptlib.search.hybrid import HybridSearchEngine
from promptlib.agents.orchestrator import AgentOrchestrator
from promptlib.optimization.engine import OptimizationEngine
from promptlib.workflows.engine import AdvancedWorkflowEngine, WorkflowGraph
from promptlib.utils.logging import logger

class PromptLib:
    def __init__(self, db_path: str = "promptlib.db"):
        self.storage = SQLiteStorage(db_path)
        self.execution_engine = ExecutionEngine()
        self.embedding_engine = EmbeddingEngine()
        self.vector_manager = VectorIndexManager(dimension=384)
        self.hybrid_search = HybridSearchEngine(self.storage, self.embedding_engine, self.vector_manager)
        self.agent_orchestrator = AgentOrchestrator(self.storage)
        self.optimizer = OptimizationEngine()
        self.workflow_engine = AdvancedWorkflowEngine(self.storage, self.execution_engine)
        logger.info("PromptLib Ultimate initialized.")

    def create_prompt(self, name: str, content: str, **kwargs) -> Prompt:
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        embedding = self.embedding_engine.generate(content)
        prompt = Prompt(name=name, content=content, content_hash=content_hash, embedding_vector=embedding, **kwargs)
        self.storage.save(prompt)
        self.vector_manager.add(prompt.id, embedding)
        logger.info(f"Prompt created and indexed: {name} ({prompt.id})")
        return prompt

    def get_prompt(self, prompt_id: UUID) -> Optional[Prompt]:
        return self.storage.get(prompt_id)

    def delete_prompt(self, prompt_id: UUID) -> None:
        self.storage.delete(prompt_id)
        logger.info(f"Prompt {prompt_id} deleted from storage.")

    def update_prompt(self, prompt_id: UUID, content: str, **kwargs) -> Prompt:
        prompt = self.get_prompt(prompt_id)
        if not prompt:
            raise ValueError("Prompt not found")
        
        prompt.content = content
        prompt.content_hash = hashlib.sha256(content.encode()).hexdigest()
        prompt.updated_at = datetime.now()
        
        # Update other fields if provided
        for key, value in kwargs.items():
            if hasattr(prompt, key):
                setattr(prompt, key, value)
        
        # Regenerate embedding and update index
        embedding = self.embedding_engine.generate(content)
        prompt.embedding_vector = embedding
        
        self.storage.save(prompt)
        # Note: VectorIndexManager needs an update method or we re-add (if it supports overwrite)
        # For now, we'll use reindex or assume add handles it if the manager is simple
        self.vector_manager.add(prompt.id, embedding)
        
        logger.info(f"Prompt updated and re-indexed: {prompt.name} ({prompt.id})")
        return prompt

    def search(self, query: str, k: int = 5, semantic_weight: float = 0.7) -> List[Prompt]:
        return self.hybrid_search.search(query, k=k, semantic_weight=semantic_weight)

    def semantic_search(self, query: str, k: int = 5) -> List[Prompt]:
        return self.hybrid_search.search(query, k=k, semantic_weight=1.0)

    def optimize_prompt(self, prompt_id: UUID) -> Dict[str, Any]:
        prompt = self.get_prompt(prompt_id)
        if not prompt:
            raise ValueError("Prompt not found")
        return self.optimizer.optimize(prompt)

    def run_agent(self, agent_id: UUID, task: str, data: Dict[str, Any]) -> Dict[str, Any]:
        return self.agent_orchestrator.run_agent(agent_id, task, data)

    def run_workflow(self, graph: WorkflowGraph, initial_context: Dict[str, Any]) -> Dict[str, Any]:
        return self.workflow_engine.execute_graph(graph, initial_context)

    def render(self, prompt_id: UUID, variables: Optional[Dict[str, Any]] = None) -> str:
        prompt = self.get_prompt(prompt_id)
        if not prompt:
            raise ValueError("Prompt not found")
        result = self.execution_engine.render(prompt, variables)
        prompt.usage_count += 1
        prompt.last_used = datetime.now()
        self.storage.save(prompt)
        return result

    def reindex(self):
        logger.info("Reindexing all prompts...")
        self.vector_manager.clear()
        all_prompts = self.storage.list()
        for p in all_prompts:
            if p.embedding_vector:
                self.vector_manager.add(p.id, p.embedding_vector)
            else:
                embedding = self.embedding_engine.generate(p.content)
                p.embedding_vector = embedding
                self.storage.save(p)
                self.vector_manager.add(p.id, embedding)
        logger.info("Reindexing complete.")
