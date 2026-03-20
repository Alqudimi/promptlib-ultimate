from typing import List
from promptlib.core.models.prompt import Prompt
from promptlib.core.interfaces.storage import StorageInterface
import difflib

class SearchService:
    def __init__(self, storage: StorageInterface):
        self.storage = storage

    def search(self, query: str, fuzzy: bool = False) -> List[Prompt]:
        # Try exact/FTS search first
        results = self.storage.search(query)
        
        if not results and fuzzy:
            # Fallback to simple fuzzy search on names and tags
            all_prompts = self.storage.list()
            scored_results = []
            for p in all_prompts:
                name_score = difflib.SequenceMatcher(None, query.lower(), p.name.lower()).ratio()
                tag_scores = [difflib.SequenceMatcher(None, query.lower(), t.lower()).ratio() for t in p.tags]
                max_tag_score = max(tag_scores) if tag_scores else 0
                
                score = max(name_score, max_tag_score)
                if score > 0.6: # Threshold
                    scored_results.append((score, p))
            
            scored_results.sort(key=lambda x: x[0], reverse=True)
            results = [p for score, p in scored_results]
            
        return results
