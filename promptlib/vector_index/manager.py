import faiss
import numpy as np
import os
import pickle
from typing import List, Tuple, Optional
from uuid import UUID
from promptlib.utils.logging import logger

class VectorIndexManager:
    def __init__(self, dimension: int = 384, index_path: str = "promptlib_vector.index"):
        self.dimension = dimension
        self.index_path = index_path
        self.map_path = index_path + ".map"
        self.index = faiss.IndexFlatL2(dimension)
        self.id_map: List[UUID] = [] # Maps index position to Prompt UUID
        
        if os.path.exists(self.index_path) and os.path.exists(self.map_path):
            self.load()

    def add(self, prompt_id: UUID, embedding: List[float]):
        vector = np.array([embedding]).astype('float32')
        self.index.add(vector)
        self.id_map.append(prompt_id)
        self.save()

    def search(self, embedding: List[float], k: int = 5) -> List[Tuple[UUID, float]]:
        if self.index.ntotal == 0:
            return []
            
        vector = np.array([embedding]).astype('float32')
        distances, indices = self.index.search(vector, k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx != -1 and idx < len(self.id_map):
                results.append((self.id_map[idx], float(dist)))
        return results

    def save(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.map_path, 'wb') as f:
            pickle.dump(self.id_map, f)

    def load(self):
        self.index = faiss.read_index(self.index_path)
        with open(self.map_path, 'rb') as f:
            self.id_map = pickle.load(f)
        logger.info(f"Loaded vector index with {self.index.ntotal} items.")

    def clear(self):
        self.index = faiss.IndexFlatL2(self.dimension)
        self.id_map = []
        if os.path.exists(self.index_path):
            os.remove(self.index_path)
        if os.path.exists(self.map_path):
            os.remove(self.map_path)
