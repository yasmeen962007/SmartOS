"""
SmartOS - Recycle Bin Application
View, restore, and permanently delete recycled items.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QListWidget, QListWidgetItem,
                              QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor


class RecycleBinApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self._setup_ui()
        self._refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Header
        hdr = QHBoxLayout()
        icon = QLabel("🗑️")
        icon.setStyleSheet("font-size: 28px;")
        hdr.addWidget(icon)
        title = QLabel("Recycle Bin")
        title.setStyleSheet("color: white; font-size: 18px; font-weight: 600;")
        hdr.addWidget(title)
        hdr.addStretch()
        empty_btn = QPushButton("🗑️  Empty Bin")
        empty_btn.setFixedHeight(32)
        empty_btn.setStyleSheet(self._danger_btn())
        empty_btn.clicked.connect(self._empty_bin)
        hdr.addWidget(empty_btn)
        layout.addLayout(hdr)

        # List
        self.item_list = QListWidget()
        self.item_list.setStyleSheet("""
            QListWidget {
                background: rgba(255,255,255,0.04);
                color: white;
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                font-size: 13px;
            }
            QListWidget::item { padding: 8px 14px; border-radius: 6px; margin: 1px; }
            QListWidget::item:selected { background: rgba(0,120,212,0.35); }
            QListWidget::item:hover { background: rgba(255,255,255,0.05); }
        """)
        layout.addWidget(self.item_list, 1)

        # Action buttons
        btn_row = QHBoxLayout()
        restore_btn = QPushButton("♻️  Restore Selected")
        restore_btn.setFixedHeight(34)
        restore_btn.setStyleSheet(self._action_btn())
        restore_btn.clicked.connect(self._restore_selected)
        btn_row.addWidget(restore_btn)

        del_btn = QPushButton("✕  Delete Permanently")
        del_btn.setFixedHeight(34)
        del_btn.setStyleSheet(self._danger_btn())
        del_btn.clicked.connect(self._delete_permanently)
        btn_row.addWidget(del_btn)
        layout.addLayout(btn_row)

    def _refresh(self):
        self.item_list.clear()
        if not self.state.recycle_bin:
            item = QListWidgetItem("  (Recycle Bin is empty)")
            item.setForeground(QColor(150, 150, 150))
            self.item_list.addItem(item)
        else:
            for i, entry in enumerate(self.state.recycle_bin):
                icon = "📁" if isinstance(entry.get("content"), dict) else "📄"
                item = QListWidgetItem(f"{icon}  {entry['name']}")
                item.setData(Qt.ItemDataRole.UserRole, i)
                self.item_list.addItem(item)

    def _restore_selected(self):
        item = self.item_list.currentItem()
        if not item:
            return
        idx = item.data(Qt.ItemDataRole.UserRole)
        if idx is None:
            return
        restored = self.state.restore_from_recycle(idx)
        if restored:
            # Put back in filesystem if it was a folder/file
            if isinstance(restored.get("content"), dict):
                self.state.fs[restored["name"]] = restored["content"]
            QMessageBox.information(self, "Restored", f"'{restored['name']}' has been restored.")
        self._refresh()

    def _delete_permanently(self):
        item = self.item_list.currentItem()
        if not item:
            return
        idx = item.data(Qt.ItemDataRole.UserRole)
        if idx is None:
            return
        entry = self.state.recycle_bin[idx]
        reply = QMessageBox.question(self, "Delete", f"Permanently delete '{entry['name']}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.state.recycle_bin.pop(idx)
            self._refresh()

    def _empty_bin(self):
        if not self.state.recycle_bin:
            return
        reply = QMessageBox.question(self, "Empty Bin", "Permanently delete all items in Recycle Bin?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.state.empty_recycle_bin()
            self._refresh()

    def _action_btn(self):
        return """
            QPushButton {
                background: rgba(0,120,212,0.3);
                color: white;
                border: 1px solid rgba(0,120,212,0.4);
                border-radius: 8px;
                font-size: 13px;
                padding: 0 12px;
            }
            QPushButton:hover { background: rgba(0,120,212,0.6); }
        """

    def _danger_btn(self):
        return """
            QPushButton {
                background: rgba(200,0,0,0.25);
                color: white;
                border: 1px solid rgba(200,0,0,0.35);
                border-radius: 8px;
                font-size: 13px;
                padding: 0 12px;
            }
            QPushButton:hover { background: rgba(200,0,0,0.5); }
        """
