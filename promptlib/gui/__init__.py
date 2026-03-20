from .app import PromptLibApp

def main():
    import sys
    from PySide6.QtWidgets import QApplication
    from qt_material import apply_stylesheet
    
    app = QApplication(sys.argv)
    apply_stylesheet(app, theme='dark_teal.xml')
    
    window = PromptLibApp()
    window.show()
    sys.exit(app.exec())
