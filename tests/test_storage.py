import pytest
import os
from uuid import uuid4
from promptlib.storage.sqlite_storage import SQLiteStorage
from promptlib.core.models.prompt import Prompt

@pytest.fixture
def storage():
    db_path = "test_storage.db"
    store = SQLiteStorage(db_path=db_path)
    yield store
    # Teardown
    if os.path.exists(db_path):
        os.remove(db_path)

def test_save_and_get_prompt(storage):
    prompt_id = uuid4()
    prompt = Prompt(id=prompt_id, name="Storage Test", content="Content")
    storage.save(prompt)
    
    retrieved = storage.get(prompt_id)
    assert retrieved is not None
    assert retrieved.id == prompt_id
    assert retrieved.name == "Storage Test"

def test_list_prompts(storage):
    p1 = Prompt(name="P1", content="C1")
    p2 = Prompt(name="P2", content="C2")
    storage.save(p1)
    storage.save(p2)
    
    prompts = storage.list()
    assert len(prompts) == 2
    assert any(p.name == "P1" for p in prompts)
    assert any(p.name == "P2" for p in prompts)

def test_delete_prompt_storage(storage):
    p1 = Prompt(name="P1", content="C1")
    storage.save(p1)
    storage.delete(p1.id)
    
    retrieved = storage.get(p1.id)
    assert retrieved is None

def test_search_storage(storage):
    p1 = Prompt(name="FindMe", content="Some unique content")
    storage.save(p1)
    
    results = storage.search("FindMe")
    assert len(results) > 0
    assert results[0].name == "FindMe"
