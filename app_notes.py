"""
SmartOS - Notes Application
Sticky-notes style notepad with save/load.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTextEdit, QListWidget,
                              QListWidgetItem, QInputDialog, QSplitter)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor


class NotesApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        if not hasattr(state, 'notes'):
            state.notes = {"Quick Note": "Write your notes here..."}
        self.current_note = None
        self._setup_ui()
        self._refresh_list()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar - note list
        sidebar = QWidget()
        sidebar.setFixedWidth(170)
        sidebar.setStyleSheet("background: rgba(0,0,0,0.2); border-right: 1px solid rgba(255,255,255,0.08);")
        side_lay = QVBoxLayout(sidebar)
        side_lay.setContentsMargins(8, 10, 8, 10)
        side_lay.setSpacing(6)

        hdr = QHBoxLayout()
        lbl = QLabel("Notes")
        lbl.setStyleSheet("color: white; font-size: 14px; font-weight: 600;")
        hdr.addWidget(lbl)
        add_btn = QPushButton("+")
        add_btn.setFixedSize(26, 26)
        add_btn.setStyleSheet("""
            QPushButton { background: #0078D4; color: white; border: none; border-radius: 13px; font-size: 16px; font-weight: bold; }
            QPushButton:hover { background: #006BBF; }
        """)
        add_btn.clicked.connect(self._new_note)
        hdr.addWidget(add_btn)
        side_lay.addLayout(hdr)

        self.note_list = QListWidget()
        self.note_list.setStyleSheet("""
            QListWidget { background: transparent; border: none; color: white; font-size: 12px; }
            QListWidget::item { padding: 8px 6px; border-radius: 6px; margin: 1px; }
            QListWidget::item:selected { background: rgba(0,120,212,0.4); }
            QListWidget::item:hover { background: rgba(255,255,255,0.06); }
        """)
        self.note_list.currentItemChanged.connect(self._load_note)
        side_lay.addWidget(self.note_list, 1)

        del_btn = QPushButton("🗑 Delete")
        del_btn.setFixedHeight(28)
        del_btn.setStyleSheet("""
            QPushButton { background: rgba(200,0,0,0.25); color: white; border: none; border-radius: 6px; font-size: 11px; }
            QPushButton:hover { background: rgba(200,0,0,0.5); }
        """)
        del_btn.clicked.connect(self._delete_note)
        side_lay.addWidget(del_btn)

        layout.addWidget(sidebar)

        # Editor
        editor_widget = QWidget()
        editor_lay = QVBoxLayout(editor_widget)
        editor_lay.setContentsMargins(0, 0, 0, 0)
        editor_lay.setSpacing(0)

        # Title bar
        title_bar = QWidget()
        title_bar.setFixedHeight(38)
        title_bar.setStyleSheet("background: rgba(255,255,255,0.03); border-bottom: 1px solid rgba(255,255,255,0.07);")
        tb_lay = QHBoxLayout(title_bar)
        tb_lay.setContentsMargins(14, 4, 14, 4)
        self.note_title_label = QLabel("Select a note")
        self.note_title_label.setStyleSheet("color: rgba(255,255,255,0.7); font-size: 13px; font-weight: 500;")
        tb_lay.addWidget(self.note_title_label)
        tb_lay.addStretch()
        save_btn = QPushButton("💾 Save")
        save_btn.setFixedHeight(28)
        save_btn.setStyleSheet("""
            QPushButton { background: rgba(0,120,212,0.4); color: white; border: none; border-radius: 6px; font-size: 12px; padding: 0 12px; }
            QPushButton:hover { background: rgba(0,120,212,0.7); }
        """)
        save_btn.clicked.connect(self._save_current)
        tb_lay.addWidget(save_btn)
        editor_lay.addWidget(title_bar)

        self.editor = QTextEdit()
        self.editor.setFont(QFont("Segoe UI", 12))
        self.editor.setStyleSheet("""
            QTextEdit {
                background: #1e2030;
                color: #cdd6f4;
                border: none;
                padding: 16px;
                font-size: 13px;
                line-height: 1.6;
            }
        """)
        self.editor.setPlaceholderText("Start writing...")
        editor_lay.addWidget(self.editor, 1)

        layout.addWidget(editor_widget, 1)

    def _refresh_list(self):
        self.note_list.clear()
        for name in self.state.notes:
            self.note_list.addItem(f"📒  {name}")
        if self.note_list.count() > 0:
            self.note_list.setCurrentRow(0)

    def _load_note(self, item):
        if not item:
            return
        name = item.text().replace("📒  ", "")
        self.current_note = name
        self.note_title_label.setText(name)
        self.editor.setPlainText(self.state.notes.get(name, ""))

    def _new_note(self):
        name, ok = QInputDialog.getText(self, "New Note", "Note title:")
        if ok and name.strip():
            self.state.notes[name.strip()] = ""
            self._refresh_list()

    def _save_current(self):
        if self.current_note:
            self.state.notes[self.current_note] = self.editor.toPlainText()

    def _delete_note(self):
        if self.current_note and self.current_note in self.state.notes:
            del self.state.notes[self.current_note]
            self.current_note = None
            self.editor.clear()
            self.note_title_label.setText("Select a note")
            self._refresh_list()
