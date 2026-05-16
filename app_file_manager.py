"""
SmartOS - File Manager Application
Full file browser with create, delete, rename, copy, paste, move.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QListWidget, QListWidgetItem,
                              QInputDialog, QMessageBox, QFrame, QToolBar,
                              QSplitter, QTreeWidget, QTreeWidgetItem, QMenu,
                              QLineEdit)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor


class FileManagerApp(QWidget):
    def __init__(self, state, start_folder=None):
        super().__init__()
        self.state = state
        self.current_path = [start_folder] if start_folder and start_folder in state.fs else []
        self._setup_ui()
        self._refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Toolbar
        toolbar = QWidget()
        toolbar.setFixedHeight(44)
        toolbar.setStyleSheet("background: rgba(255,255,255,0.05); border-bottom: 1px solid rgba(255,255,255,0.08);")
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(8, 4, 8, 4)
        tb_layout.setSpacing(4)

        self.back_btn = QPushButton("←")
        self.back_btn.setFixedSize(30, 30)
        self.back_btn.clicked.connect(self._go_back)
        self.back_btn.setStyleSheet(self._btn_style())
        tb_layout.addWidget(self.back_btn)

        self.home_btn = QPushButton("🏠")
        self.home_btn.setFixedSize(30, 30)
        self.home_btn.clicked.connect(self._go_home)
        self.home_btn.setStyleSheet(self._btn_style())
        tb_layout.addWidget(self.home_btn)

        self.path_label = QLabel("/")
        self.path_label.setStyleSheet("color: rgba(255,255,255,0.7); font-size: 12px; margin: 0 8px;")
        tb_layout.addWidget(self.path_label, 1)

        new_file_btn = QPushButton("+ File")
        new_file_btn.setFixedSize(65, 28)
        new_file_btn.clicked.connect(self._new_file)
        new_file_btn.setStyleSheet(self._btn_style("#0078D4", "#006BBF"))
        tb_layout.addWidget(new_file_btn)

        new_dir_btn = QPushButton("+ Folder")
        new_dir_btn.setFixedSize(75, 28)
        new_dir_btn.clicked.connect(self._new_folder)
        new_dir_btn.setStyleSheet(self._btn_style("#0078D4", "#006BBF"))
        tb_layout.addWidget(new_dir_btn)

        paste_btn = QPushButton("📋 Paste")
        paste_btn.setFixedSize(75, 28)
        paste_btn.clicked.connect(self._paste)
        paste_btn.setStyleSheet(self._btn_style())
        tb_layout.addWidget(paste_btn)

        layout.addWidget(toolbar)

        # File list
        self.file_list = QListWidget()
        self.file_list.setStyleSheet("""
            QListWidget {
                background: transparent;
                color: white;
                border: none;
                padding: 6px;
                font-size: 13px;
            }
            QListWidget::item {
                padding: 8px 12px;
                border-radius: 6px;
                margin: 1px;
            }
            QListWidget::item:selected { background: rgba(0,120,212,0.4); }
            QListWidget::item:hover { background: rgba(255,255,255,0.06); }
        """)
        self.file_list.itemDoubleClicked.connect(self._on_double_click)
        self.file_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.file_list.customContextMenuRequested.connect(self._show_context_menu)
        layout.addWidget(self.file_list, 1)

        # Status bar
        self.status_bar = QLabel("")
        self.status_bar.setFixedHeight(24)
        self.status_bar.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 11px; padding: 0 12px; background: rgba(0,0,0,0.2);")
        layout.addWidget(self.status_bar)

    def _get_current_dir(self):
        node = self.state.fs
        for part in self.current_path:
            node = node[part].get("children", {})
        return node

    def _refresh(self):
        self.file_list.clear()
        current = self._get_current_dir()

        # Add ".." if not at root
        if self.current_path:
            item = QListWidgetItem("📁  ..")
            item.setData(Qt.ItemDataRole.UserRole, {"name": "..", "type": "back"})
            self.file_list.addItem(item)

        for name, data in current.items():
            icon = "📁" if data["type"] == "folder" else "📄"
            item = QListWidgetItem(f"{icon}  {name}")
            item.setData(Qt.ItemDataRole.UserRole, {"name": name, "type": data["type"]})
            self.file_list.addItem(item)

        path_str = "/" + "/".join(self.current_path) if self.current_path else "/"
        self.path_label.setText(path_str)
        count = len(current)
        self.status_bar.setText(f"  {count} items")

    def _on_double_click(self, item):
        data = item.data(Qt.ItemDataRole.UserRole)
        if data["type"] == "back":
            self._go_back()
        elif data["type"] == "folder":
            self.current_path.append(data["name"])
            self._refresh()
        else:
            self._open_file(data["name"])

    def _go_back(self):
        if self.current_path:
            self.current_path.pop()
            self._refresh()

    def _go_home(self):
        self.current_path = []
        self._refresh()

    def _new_file(self):
        name, ok = QInputDialog.getText(self, "New File", "File name:")
        if ok and name.strip():
            fn = name.strip()
            if not fn.endswith(".txt"):
                fn += ".txt"
            current = self._get_current_dir()
            current[fn] = {"type": "file", "content": ""}
            self._refresh()

    def _new_folder(self):
        name, ok = QInputDialog.getText(self, "New Folder", "Folder name:")
        if ok and name.strip():
            current = self._get_current_dir()
            current[name.strip()] = {"type": "folder", "children": {}}
            self._refresh()

    def _show_context_menu(self, pos):
        item = self.file_list.itemAt(pos)
        if not item:
            return
        data = item.data(Qt.ItemDataRole.UserRole)
        if data["type"] == "back":
            return

        menu = QMenu(self)
        menu.setStyleSheet(self._menu_style())
        menu.addAction("📂 Open", lambda: self._on_double_click(item))
        menu.addSeparator()
        menu.addAction("✏️ Rename", lambda: self._rename_item(data["name"]))
        menu.addAction("📋 Copy", lambda: self._copy_item(data))
        menu.addAction("✂️ Cut", lambda: self._cut_item(data))
        menu.addSeparator()
        menu.addAction("🗑️ Delete", lambda: self._delete_item(data["name"]))
        menu.exec(self.file_list.mapToGlobal(pos))

    def _rename_item(self, old_name):
        new_name, ok = QInputDialog.getText(self, "Rename", "New name:", text=old_name)
        if ok and new_name.strip() and new_name != old_name:
            current = self._get_current_dir()
            current[new_name.strip()] = current.pop(old_name)
            self._refresh()

    def _copy_item(self, data):
        current = self._get_current_dir()
        self.state.clipboard = {"name": data["name"], "data": current.get(data["name"])}
        self.state.clipboard_op = "copy"

    def _cut_item(self, data):
        current = self._get_current_dir()
        self.state.clipboard = {"name": data["name"], "data": current.get(data["name"]), "source": current}
        self.state.clipboard_op = "cut"

    def _paste(self):
        if not self.state.clipboard:
            return
        current = self._get_current_dir()
        name = self.state.clipboard["name"]
        data = self.state.clipboard["data"]
        current[name] = data
        if self.state.clipboard_op == "cut" and "source" in self.state.clipboard:
            src = self.state.clipboard["source"]
            if name in src:
                del src[name]
        self.state.clipboard = None
        self._refresh()

    def _delete_item(self, name):
        reply = QMessageBox.question(self, "Delete", f"Move '{name}' to Recycle Bin?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            current = self._get_current_dir()
            item_data = current.pop(name, None)
            if item_data:
                self.state.delete_to_recycle(name, item_data)
            self._refresh()

    def _open_file(self, name):
        current = self._get_current_dir()
        f = current.get(name, {})
        if f.get("type") == "file":
            from PyQt6.QtWidgets import QDialog, QTextEdit, QPushButton, QVBoxLayout
            dlg = QDialog(self)
            dlg.setWindowTitle(name)
            dlg.resize(500, 350)
            dlg.setStyleSheet("background: #1e1e2e; color: white;")
            lay = QVBoxLayout(dlg)
            ed = QTextEdit()
            ed.setFont(QFont("Courier New", 11))
            ed.setPlainText(f.get("content", ""))
            ed.setStyleSheet("background: #1e1e2e; color: #cdd6f4; border: none;")
            lay.addWidget(ed)
            save_btn = QPushButton("💾 Save")
            save_btn.setStyleSheet("background: #0078D4; color: white; border: none; border-radius: 6px; padding: 6px 16px;")
            save_btn.clicked.connect(lambda: (f.update({"content": ed.toPlainText()}), dlg.accept()))
            lay.addWidget(save_btn)
            dlg.exec()

    def _btn_style(self, bg="rgba(255,255,255,0.08)", hover="rgba(255,255,255,0.15)"):
        return f"""
            QPushButton {{
                background: {bg};
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 12px;
                padding: 0 6px;
            }}
            QPushButton:hover {{ background: {hover}; }}
        """

    def _menu_style(self):
        return """
            QMenu {
                background: rgba(15,25,50,0.97);
                color: white;
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                padding: 4px;
                font-size: 12px;
            }
            QMenu::item { padding: 6px 18px 6px 10px; border-radius: 5px; }
            QMenu::item:selected { background: rgba(0,120,212,0.5); }
        """
