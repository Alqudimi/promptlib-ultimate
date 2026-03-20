import sys
import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"

# Add the project directory to sys.path to allow importing promptlib
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from promptlib.core.api import PromptLib
from promptlib.gui.app import PromptLibApp
from PySide6.QtWidgets import QApplication
import pytest

def test_api_initialization():
    """Test if the API initializes correctly."""
    api = PromptLib(db_path="test_promptlib.db")
    assert api is not None
    assert os.path.exists("test_promptlib.db")
    # Clean up
    if os.path.exists("test_promptlib.db"):
        os.remove("test_promptlib.db")

def test_gui_app_creation():
    """Test if the GUI app can be instantiated without errors."""
    app = QApplication(sys.argv)
    window = PromptLibApp()
    assert window is not None
    assert window.windowTitle() == "PromptLib Ultimate - واجهة إدارة المطالبات"
    # Don't show or exec to avoid blocking tests
    app.quit()

if __name__ == "__main__":
    print("Running basic integration tests...")
    try:
        test_api_initialization()
        print("[PASS] API Initialization")
        test_gui_app_creation()
        print("[PASS] GUI App Creation")
        print("\nAll basic tests passed successfully!")
    except Exception as e:
        print(f"[FAIL] Tests failed with error: {e}")
        sys.exit(1)
