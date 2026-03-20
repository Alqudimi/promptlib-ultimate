import json
import sqlite3
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime
from promptlib.core.models.prompt import Prompt
from promptlib.core.interfaces.storage import StorageInterface

class SQLiteStorage(StorageInterface):
    def __init__(self, db_path: str = "promptlib.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS prompts (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    content TEXT NOT NULL,
                    variables TEXT,
                    tags TEXT,
                    category TEXT,
                    version TEXT,
                    author TEXT,
                    created_at TEXT,
                    updated_at TEXT,
                    usage_count INTEGER,
                    last_used TEXT,
                    metadata TEXT,
                    checksum TEXT,
                    content_hash TEXT,
                    embedding_vector TEXT
                )
            """)
            conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS prompts_fts USING fts5(id UNINDEXED, name, content, description, tags)")

    def _to_prompt(self, row) -> Prompt:
        data = list(row)
        # Handle JSON fields
        data[4] = json.loads(data[4]) if data[4] else {} # variables
        data[5] = json.loads(data[5]) if data[5] else [] # tags
        data[12] = json.loads(data[12]) if data[12] else {} # metadata
        data[16] = json.loads(data[16]) if data[16] else None # embedding_vector
        
        return Prompt(
            id=UUID(data[0]),
            name=data[1],
            description=data[2],
            content=data[3],
            variables=data[4],
            tags=data[5],
            category=data[6],
            version=data[7],
            author=data[8],
            created_at=datetime.fromisoformat(data[9]),
            updated_at=datetime.fromisoformat(data[10]),
            usage_count=data[11],
            last_used=datetime.fromisoformat(data[12]) if data[12] else None,
            metadata=data[13],
            checksum=data[14],
            content_hash=data[15],
            embedding_vector=data[16]
        )

    def save(self, prompt: Prompt) -> None:
        with sqlite3.connect(self.db_path) as conn:
            prompt_data = prompt.model_dump()
            prompt_data['id'] = str(prompt_data['id'])
            prompt_data['variables'] = json.dumps(prompt_data['variables'])
            prompt_data['tags'] = json.dumps(prompt_data['tags'])
            prompt_data['metadata'] = json.dumps(prompt_data['metadata'])
            prompt_data['embedding_vector'] = json.dumps(prompt_data['embedding_vector'])
            prompt_data['created_at'] = prompt_data['created_at'].isoformat()
            prompt_data['updated_at'] = prompt_data['updated_at'].isoformat()
            prompt_data['last_used'] = prompt_data['last_used'].isoformat() if prompt_data['last_used'] else None

            columns = ', '.join(prompt_data.keys())
            placeholders = ', '.join(['?'] * len(prompt_data))
            sql = f"INSERT OR REPLACE INTO prompts ({columns}) VALUES ({placeholders})"
            conn.execute(sql, list(prompt_data.values()))
            
            # Update FTS
            conn.execute("DELETE FROM prompts_fts WHERE id = ?", (prompt_data['id'],))
            conn.execute("INSERT INTO prompts_fts (id, name, content, description, tags) VALUES (?, ?, ?, ?, ?)",
                         (prompt_data['id'], prompt_data['name'], prompt_data['content'], prompt_data['description'], prompt_data['tags']))

    def get(self, prompt_id: UUID) -> Optional[Prompt]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM prompts WHERE id = ?", (str(prompt_id),))
            row = cursor.fetchone()
            if row:
                # Need to manually map because of schema changes and potential index issues in previous steps
                return self._to_prompt_manual(row)
        return None

    def _to_prompt_manual(self, row) -> Prompt:
        # Robust mapping for Enterprise schema
        return Prompt(
            id=UUID(row[0]),
            name=row[1],
            description=row[2],
            content=row[3],
            variables=json.loads(row[4]) if row[4] else {},
            tags=json.loads(row[5]) if row[5] else [],
            category=row[6],
            version=row[7],
            author=row[8],
            created_at=datetime.fromisoformat(row[9]),
            updated_at=datetime.fromisoformat(row[10]),
            usage_count=row[11],
            last_used=datetime.fromisoformat(row[12]) if row[12] else None,
            metadata=json.loads(row[13]) if row[13] else {},
            checksum=row[14],
            content_hash=row[15],
            embedding_vector=json.loads(row[16]) if row[16] else None
        )

    def delete(self, prompt_id: UUID) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM prompts WHERE id = ?", (str(prompt_id),))
            conn.execute("DELETE FROM prompts_fts WHERE id = ?", (str(prompt_id),))

    def list(self, filters: Optional[Dict[str, Any]] = None) -> List[Prompt]:
        with sqlite3.connect(self.db_path) as conn:
            sql = "SELECT * FROM prompts"
            params = []
            if filters:
                clauses = [f"{k} = ?" for k in filters.keys()]
                sql += " WHERE " + " AND ".join(clauses)
                params = list(filters.values())
            
            cursor = conn.execute(sql, params)
            return [self._to_prompt_manual(row) for row in cursor.fetchall()]

    def search(self, query: str) -> List[Prompt]:
        with sqlite3.connect(self.db_path) as conn:
            sql = """
                SELECT p.* FROM prompts p
                JOIN prompts_fts f ON p.id = f.id
                WHERE prompts_fts MATCH ?
                ORDER BY rank
            """
            cursor = conn.execute(sql, (query,))
            return [self._to_prompt_manual(row) for row in cursor.fetchall()]
