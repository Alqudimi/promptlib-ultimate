from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4
from pydantic import BaseModel, Field

class Prompt(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    description: Optional[str] = ""
    content: str
    variables: Dict[str, Any] = Field(default_factory=dict)
    tags: List[str] = Field(default_factory=list)
    category: str = "general"
    version: str = "1.0.0"
    author: Optional[str] = "system"
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    usage_count: int = 0
    last_used: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    checksum: Optional[str] = None
    content_hash: Optional[str] = None
    embedding_vector: Optional[List[float]] = None

class PromptVersion(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    prompt_id: UUID
    version: str
    content: str
    created_at: datetime = Field(default_factory=datetime.now)
    checksum: str
