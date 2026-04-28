import sys
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLineEdit, QListWidget, QTextEdit, 
                             QLabel, QSplitter, QFrame, QMessageBox, QInputDialog)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont
import qtawesome as qta
from promptlib.core.api import PromptLib

class PromptLibApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.api = PromptLib()
        self.init_ui()
        self.load_prompts()

    def init_ui(self):
        self.setWindowTitle("PromptLib Ultimate - واجهة إدارة المطالبات")
        self.resize(1100, 700)

        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(280)
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)

        # Search Bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("ابحث عن مطالبة...")
        self.search_input.textChanged.connect(self.search_prompts)
        sidebar_layout.addWidget(self.search_input)

        # Prompt List
        self.prompt_list = QListWidget()
        self.prompt_list.itemClicked.connect(self.display_prompt)
        sidebar_layout.addWidget(self.prompt_list)

        # Add Button
        self.add_btn = QPushButton(qta.icon('fa5s.plus', color='white'), " إضافة مطالبة جديدة")
        self.add_btn.clicked.connect(self.add_prompt)
        sidebar_layout.addWidget(self.add_btn)

        main_layout.addWidget(sidebar)

        # Content Area
        content_area = QFrame()
        content_layout = QVBoxLayout(content_area)
        
        # Splitter for Content
        splitter = QSplitter(Qt.Vertical)

        # Editor Section
        editor_widget = QWidget()
        editor_layout = QVBoxLayout(editor_widget)
        
        header_layout = QHBoxLayout()
        self.title_label = QLabel("حدد مطالبة من القائمة")
        self.title_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header_layout.addWidget(self.title_label)
        
        self.save_btn = QPushButton(qta.icon('fa5s.save', color='white'), " حفظ")
        self.save_btn.clicked.connect(self.save_current_prompt)
        self.save_btn.setEnabled(False)
        header_layout.addWidget(self.save_btn)
        
        editor_layout.addLayout(header_layout)

        self.content_editor = QTextEdit()
        self.content_editor.setPlaceholderText("محتوى المطالبة يظهر هنا...")
        editor_layout.addWidget(self.content_editor)
        
        splitter.addWidget(editor_widget)

        # Preview/Action Section
        action_widget = QWidget()
        action_layout = QVBoxLayout(action_widget)
        
        action_bar = QHBoxLayout()
        self.render_btn = QPushButton(qta.icon('fa5s.play', color='white'), " تنفيذ (Render)")
        self.render_btn.clicked.connect(self.render_prompt)
        self.render_btn.setEnabled(False)
        
        self.optimize_btn = QPushButton(qta.icon('fa5s.magic', color='white'), " تحسين (Optimize)")
        self.optimize_btn.clicked.connect(self.optimize_prompt)
        self.optimize_btn.setEnabled(False)

        self.delete_btn = QPushButton(qta.icon('fa5s.trash', color='white'), " حذف")
        self.delete_btn.clicked.connect(self.delete_prompt)
        self.delete_btn.setEnabled(False)

        action_bar.addWidget(self.render_btn)
        action_bar.addWidget(self.optimize_btn)
        action_bar.addWidget(self.delete_btn)
        action_layout.addLayout(action_bar)

        self.result_view = QTextEdit()
        self.result_view.setReadOnly(True)
        self.result_view.setPlaceholderText("النتائج تظهر هنا...")
        action_layout.addWidget(self.result_view)

        splitter.addWidget(action_widget)
        content_layout.addWidget(splitter)
        
        main_layout.addWidget(content_area)

        self.current_prompt_id = None

    def load_prompts(self):
        self.prompt_list.clear()
        prompts = self.api.storage.list()
        for p in prompts:
            self.prompt_list.addItem(p.name)
            self.prompt_list.item(self.prompt_list.count()-1).setData(Qt.UserRole, str(p.id))

    def search_prompts(self, text):
        if not text:
            self.load_prompts()
            return
        results = self.api.search(text)
        self.prompt_list.clear()
        for p in results:
            self.prompt_list.addItem(p.name)
            self.prompt_list.item(self.prompt_list.count()-1).setData(Qt.UserRole, str(p.id))

    def display_prompt(self, item):
        prompt_id = item.data(Qt.UserRole)
        prompt = self.api.get_prompt(prompt_id)
        if prompt:
            self.current_prompt_id = prompt.id
            self.title_label.setText(prompt.name)
            self.content_editor.setPlainText(prompt.content)
            self.save_btn.setEnabled(True)
            self.render_btn.setEnabled(True)
            self.optimize_btn.setEnabled(True)
            self.delete_btn.setEnabled(True)
            self.result_view.clear()

    def add_prompt(self):
        name, ok = QInputDialog.getText(self, "إضافة مطالبة", "اسم المطالبة:")
        if ok and name:
            prompt = self.api.create_prompt(name, "اكتب محتوى المطالبة هنا...")
            self.load_prompts()
            # Select the new prompt
            for i in range(self.prompt_list.count()):
                if self.prompt_list.item(i).data(Qt.UserRole) == str(prompt.id):
                    self.prompt_list.setCurrentRow(i)
                    self.display_prompt(self.prompt_list.item(i))
                    break

    def save_current_prompt(self):
        if not self.current_prompt_id: return
        try:
            content = self.content_editor.toPlainText()
            self.api.update_prompt(self.current_prompt_id, content)
            QMessageBox.information(self, "نجاح", "تم حفظ وتحديث فهرس المطالبة بنجاح!")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل الحفظ: {str(e)}")

    def render_prompt(self):
        if not self.current_prompt_id: return
        try:
            result = self.api.render(self.current_prompt_id)
            self.result_view.setPlainText(result)
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل التنفيذ: {str(e)}")

    def optimize_prompt(self):
        if not self.current_prompt_id: return
        try:
            optimization = self.api.optimize_prompt(self.current_prompt_id)
            self.result_view.setPlainText(f"اقتراحات التحسين:\n{optimization.get('suggestions', 'لا توجد اقتراحات')}")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل التحسين: {str(e)}")

    def delete_prompt(self):
        if not self.current_prompt_id: return
        reply = QMessageBox.question(self, "تأكيد الحذف", "هل أنت متأكد من حذف هذه المطالبة؟",
                                   QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.api.delete_prompt(self.current_prompt_id)
            self.current_prompt_id = None
            self.title_label.setText("حدد مطالبة من القائمة")
            self.content_editor.clear()
            self.save_btn.setEnabled(False)
            self.render_btn.setEnabled(False)
            self.optimize_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
            self.load_prompts()
