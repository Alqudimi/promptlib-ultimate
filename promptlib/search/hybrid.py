from typing import List, Tuple, Dict, Any
from uuid import UUID
from promptlib.core.models.prompt import Prompt
from promptlib.embeddings.engine import EmbeddingEngine
from promptlib.vector_index.manager import VectorIndexManager
from promptlib.core.interfaces.storage import StorageInterface

class HybridSearchEngine:
    def __init__(self, storage: StorageInterface, embedding_engine: EmbeddingEngine, vector_manager: VectorIndexManager):
        self.storage = storage
        self.embedding_engine = embedding_engine
        self.vector_manager = vector_manager

    def search(self, query: str, k: int = 5, semantic_weight: float = 0.7) -> List[Prompt]:
        # 1. Keyword Search (FTS5 via Storage)
        keyword_results = self.storage.search(query)
        keyword_ids = {p.id for p in keyword_results}
        
        # 2. Semantic Search
        query_embedding = self.embedding_engine.generate(query)
        semantic_results = self.vector_manager.search(query_embedding, k=k*2) # Get more for re-ranking
        
        # 3. Combine and Rank
        combined_scores: Dict[UUID, float] = {}
        
        # Boost semantic results
        for prompt_id, distance in semantic_results:
            # Distance is L2, smaller is better. Convert to score (inverse)
            score = 1.0 / (1.0 + distance)
            combined_scores[prompt_id] = score * semantic_weight
            
        # Boost keyword results
        for prompt in keyword_results:
            if prompt.id in combined_scores:
                combined_scores[prompt.id] += (1.0 - semantic_weight)
            else:
                combined_scores[prompt.id] = (1.0 - semantic_weight)
                
        # Sort by score
        sorted_ids = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Fetch final prompt objects
        final_results = []
        for prompt_id, _ in sorted_ids[:k]:
            prompt = self.storage.get(prompt_id)
            if prompt:
                final_results.append(prompt)
                
        return final_results
