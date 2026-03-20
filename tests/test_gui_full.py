import sys
import os
import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

# Ensure offscreen platform for CI/Sandbox
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from promptlib.gui.app import PromptLibApp

@pytest.fixture
def app():
    # Only one QApplication instance is allowed per process
    if not QApplication.instance():
        q_app = QApplication(sys.argv)
    else:
        q_app = QApplication.instance()
    
    db_path = "test_gui_promptlib.db"
    if os.path.exists(db_path): os.remove(db_path)
    
    # We need to monkeypatch the API to use the test db
    from promptlib.core.api import PromptLib
    test_api = PromptLib(db_path=db_path)
    
    window = PromptLibApp()
    window.api = test_api
    window.load_prompts()
    
    yield window
    # Clean up
    window.close()
    if os.path.exists(db_path):
        os.remove(db_path)

def test_gui_initial_state(app):
    """Test the initial state of the GUI."""
    assert app.windowTitle() == "PromptLib Ultimate - واجهة إدارة المطالبات"
    assert app.prompt_list.count() == 0
    assert not app.save_btn.isEnabled()
    assert not app.render_btn.isEnabled()

def test_gui_add_prompt_flow(app, monkeypatch):
    """Test adding a prompt through the GUI."""
    # Mock the input dialog to return a prompt name
    def mock_get_text(*args, **kwargs):
        return "Test Prompt From GUI", True
    
    from PySide6.QtWidgets import QInputDialog
    monkeypatch.setattr(QInputDialog, "getText", mock_get_text)
    
    # Simulate clicking the add button
    app.add_btn.click()
    
    # Check if prompt was added to the list
    assert app.prompt_list.count() == 1
    assert app.prompt_list.item(0).text() == "Test Prompt From GUI"
    
    # Check if the prompt is selected and editor is populated
    assert app.title_label.text() == "Test Prompt From GUI"
    assert app.save_btn.isEnabled()
    assert app.render_btn.isEnabled()

def test_gui_search_flow(app):
    """Test searching for a prompt."""
    # Create some prompts via API directly for testing
    # Use very distinct content to ensure search works as expected
    app.api.create_prompt("UniqueAlpha", "This is the first unique content")
    app.api.create_prompt("UniqueBeta", "This is the second unique content")
    app.load_prompts()
    
    assert app.prompt_list.count() == 2
    
    # Search for "UniqueAlpha"
    app.search_prompts("UniqueAlpha")
    # Hybrid search should definitely return UniqueAlpha as top result
    assert app.prompt_list.count() >= 1
    assert app.prompt_list.item(0).text() == "UniqueAlpha"
    
    # Clear search
    app.search_prompts("")
    assert app.prompt_list.count() == 2

def test_gui_render_flow(app):
    """Test rendering a prompt."""
    prompt = app.api.create_prompt("RenderTest", "Hello, World!")
    app.load_prompts()
    
    # Select the prompt
    item = app.prompt_list.item(0)
    app.display_prompt(item)
    
    # Click render
    app.render_btn.click()
    
    # Check result view
    assert app.result_view.toPlainText() == "Hello, World!"
