from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from uuid import UUID
from promptlib.core.models.prompt import Prompt

class StorageInterface(ABC):
    @abstractmethod
    def save(self, prompt: Prompt) -> None:
        pass

    @abstractmethod
    def get(self, prompt_id: UUID) -> Optional[Prompt]:
        pass

    @abstractmethod
    def delete(self, prompt_id: UUID) -> None:
        pass

    @abstractmethod
    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Prompt]:
        pass

    @abstractmethod
    def search(self, query: str) -> List[Prompt]:
        pass
