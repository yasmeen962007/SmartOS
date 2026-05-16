"""
SmartOS - Text Editor Application
Simple but functional text editor with file open/save.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTextEdit, QFileDialog, QInputDialog,
                              QMessageBox, QFrame, QFontComboBox, QSpinBox,
                              QComboBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QTextCursor, QColor


class TextEditorApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self.current_file = None
        self.modified = False
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Menu bar
        menu_bar = QWidget()
        menu_bar.setFixedHeight(36)
        menu_bar.setStyleSheet("background: rgba(255,255,255,0.04); border-bottom: 1px solid rgba(255,255,255,0.08);")
        mb_layout = QHBoxLayout(menu_bar)
        mb_layout.setContentsMargins(8, 2, 8, 2)
        mb_layout.setSpacing(2)

        for label, action in [("New", self._new), ("Open", self._open), ("Save", self._save),
                               ("Save As", self._save_as)]:
            btn = QPushButton(label)
            btn.setFixedHeight(28)
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: rgba(255,255,255,0.75);
                    border: none;
                    border-radius: 5px;
                    padding: 0 12px;
                    font-size: 13px;
                }
                QPushButton:hover { background: rgba(255,255,255,0.1); }
            """)
            btn.clicked.connect(action)
            mb_layout.addWidget(btn)

        mb_layout.addStretch()

        # Font controls
        self.font_family = QFontComboBox()
        self.font_family.setFixedWidth(140)
        self.font_family.setCurrentFont(QFont("Courier New"))
        self.font_family.currentFontChanged.connect(self._update_font)
        self.font_family.setStyleSheet("background: rgba(255,255,255,0.08); color: white; border: none; border-radius: 4px; padding: 2px 6px;")
        mb_layout.addWidget(self.font_family)

        self.font_size = QSpinBox()
        self.font_size.setRange(8, 72)
        self.font_size.setValue(12)
        self.font_size.setFixedWidth(55)
        self.font_size.valueChanged.connect(self._update_font)
        self.font_size.setStyleSheet("background: rgba(255,255,255,0.08); color: white; border: none; border-radius: 4px; padding: 2px;")
        mb_layout.addWidget(self.font_size)

        layout.addWidget(menu_bar)

        # Editor
        self.editor = QTextEdit()
        self.editor.setFont(QFont("Courier New", 12))
        self.editor.setStyleSheet("""
            QTextEdit {
                background: #1e1e2e;
                color: #cdd6f4;
                border: none;
                padding: 16px;
                selection-background-color: #363a4f;
            }
        """)
        self.editor.textChanged.connect(lambda: setattr(self, 'modified', True))
        layout.addWidget(self.editor, 1)

        # Status bar
        self.status = QLabel("  New Document  |  Ln 1, Col 1")
        self.status.setFixedHeight(22)
        self.status.setStyleSheet("color: rgba(255,255,255,0.35); font-size: 11px; background: rgba(0,0,0,0.2); padding: 0 10px;")
        layout.addWidget(self.status)
        self.editor.cursorPositionChanged.connect(self._update_status)

    def _update_font(self):
        font = self.font_family.currentFont()
        font.setPointSize(self.font_size.value())
        self.editor.setFont(font)

    def _update_status(self):
        cursor = self.editor.textCursor()
        ln = cursor.blockNumber() + 1
        col = cursor.columnNumber() + 1
        fname = self.current_file or "Untitled"
        mod = " ●" if self.modified else ""
        self.status.setText(f"  {fname}{mod}  |  Ln {ln}, Col {col}")

    def _new(self):
        if self.modified:
            r = QMessageBox.question(self, "Unsaved", "Discard changes?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if r != QMessageBox.StandardButton.Yes:
                return
        self.editor.clear()
        self.current_file = None
        self.modified = False

    def _open(self):
        # List files from Documents folder
        docs = self.state.fs.get("Documents", {}).get("children", {})
        names = list(docs.keys())
        if not names:
            QMessageBox.information(self, "Open", "No files found in Documents.")
            return
        name, ok = QInputDialog.getItem(self, "Open File", "Select file:", names, 0, False)
        if ok:
            content = docs[name].get("content", "")
            self.editor.setPlainText(content)
            self.current_file = name
            self.modified = False

    def _save(self):
        if not self.current_file:
            self._save_as()
            return
        docs = self.state.fs.get("Documents", {}).get("children", {})
        if self.current_file not in docs:
            docs[self.current_file] = {"type": "file", "content": ""}
        docs[self.current_file]["content"] = self.editor.toPlainText()
        self.modified = False
        self._update_status()

    def _save_as(self):
        name, ok = QInputDialog.getText(self, "Save As", "File name:")
        if ok and name.strip():
            fn = name.strip()
            if not fn.endswith(".txt"):
                fn += ".txt"
            self.current_file = fn
            self._save()
