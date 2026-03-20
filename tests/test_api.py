import pytest
import os
from uuid import UUID
from promptlib.core.api import PromptLib

@pytest.fixture
def api():
    # Use a temporary database for testing
    db_path = "test_api_promptlib.db"
    if os.path.exists(db_path): os.remove(db_path)
    lib = PromptLib(db_path=db_path)
    yield lib
    # Teardown
    if os.path.exists(db_path):
        os.remove(db_path)

def test_create_prompt(api):
    prompt = api.create_prompt("Test Prompt", "Hello, {{name}}!")
    assert prompt is not None
    assert prompt.name == "Test Prompt"
    assert prompt.content == "Hello, {{name}}!"
    assert isinstance(prompt.id, UUID)

def test_get_prompt(api):
    created_prompt = api.create_prompt("Test Get", "Content here")
    retrieved_prompt = api.get_prompt(created_prompt.id)
    assert retrieved_prompt is not None
    assert retrieved_prompt.id == created_prompt.id
    assert retrieved_prompt.name == "Test Get"

def test_delete_prompt(api):
    prompt = api.create_prompt("Test Delete", "Content to delete")
    api.delete_prompt(prompt.id)
    retrieved_prompt = api.get_prompt(prompt.id)
    assert retrieved_prompt is None

def test_render_prompt(api):
    prompt = api.create_prompt("Test Render", "Hello, {{name}}!")
    result = api.render(prompt.id, {"name": "World"})
    assert result == "Hello, World!"

def test_search_prompt(api):
    api.create_prompt("Searchable 1", "This is a test prompt about apples")
    api.create_prompt("Searchable 2", "This is a test prompt about bananas")
    
    results = api.search("apples")
    assert len(results) > 0
    assert any("Searchable 1" in p.name for p in results)
