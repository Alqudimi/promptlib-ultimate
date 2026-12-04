import pytest
from unittest.mock import MagicMock, patch
from uuid import uuid4
from promptlib.core.api import PromptLib
from promptlib.core.models.prompt import Prompt

@patch('promptlib.core.api.SQLiteStorage')
@patch('promptlib.core.api.EmbeddingEngine')
@patch('promptlib.core.api.VectorIndexManager')
@patch('promptlib.core.api.HybridSearchEngine')
def test_update_prompt_logic(mock_hybrid, mock_vector, mock_embedding, mock_storage):
    # Setup
    lib = PromptLib()
    prompt_id = uuid4()
    existing_prompt = Prompt(id=prompt_id, name="Test", content="Old Content")
    lib.storage.get.return_value = existing_prompt
    mock_embedding.return_value.generate.return_value = [0.1, 0.2, 0.3]
    
    # Execute
    updated_prompt = lib.update_prompt(prompt_id, "New Content")
    
    # Assert
    assert updated_prompt.content == "New Content"
    assert updated_prompt.content_hash is not None
    lib.storage.save.assert_called()
    lib.vector_manager.add.assert_called_with(prompt_id, [0.1, 0.2, 0.3])
    print("\nUpdate logic test passed!")

if __name__ == "__main__":
    test_update_prompt_logic()
