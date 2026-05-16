"""
SmartOS - Start Menu
Windows-style start menu with pinned apps, user info, and quick actions.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QScrollArea, QGridLayout,
                              QLineEdit, QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QFont


PINNED_APPS = [
    ("📁", "File Manager",  "file_manager"),
    ("🖥️", "Terminal",      "terminal"),
    ("📝", "Text Editor",   "text_editor"),
    ("🧮", "Calculator",    "calculator"),
    ("🎨", "Paint",         "paint"),
    ("📅", "Calendar",      "calendar"),
    ("📒", "Notes",         "notes"),
    ("🌐", "Browser",       "browser"),
    ("📋", "Task Manager",  "task_manager"),
    ("📱", "I/O Devices",   "io_devices"),
    ("🔧", "Settings",      "settings"),
    ("ℹ️", "About SmartOS", "about"),
]


class StartMenu(QWidget):
    app_launched = pyqtSignal(str)

    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Popup)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(0, -5)
        self.setGraphicsEffect(shadow)
        self._setup_ui()

    def _setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        container = QFrame()
        container.setStyleSheet("""
            QFrame {
                background: rgba(10, 18, 38, 0.97);
                border-radius: 14px;
                border: 1px solid rgba(255,255,255,0.1);
            }
        """)
        outer.addWidget(container)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        # Search
        search = QLineEdit()
        search.setPlaceholderText("🔍  Search apps...")
        search.setFixedHeight(36)
        search.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.08);
                color: white;
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 18px;
                padding: 0 14px;
                font-size: 13px;
            }
            QLineEdit:focus { border-color: #0078D4; }
        """)
        layout.addWidget(search)

        # Pinned label
        lbl = QLabel("  Pinned")
        lbl.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 11px; letter-spacing: 1px;")
        layout.addWidget(lbl)

        # App grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        grid_widget = QWidget()
        grid_widget.setStyleSheet("background: transparent;")
        grid = QGridLayout(grid_widget)
        grid.setSpacing(6)
        grid.setContentsMargins(0, 0, 0, 0)

        for i, (icon, name, action) in enumerate(PINNED_APPS):
            btn = self._make_app_btn(icon, name, action)
            row, col = divmod(i, 3)
            grid.addWidget(btn, row, col)

        scroll.setWidget(grid_widget)
        layout.addWidget(scroll, 1)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: rgba(255,255,255,0.1); border: none; max-height: 1px;")
        layout.addWidget(sep)

        # User bar at bottom
        user_bar = QHBoxLayout()
        user_icon = QLabel("👤")
        user_icon.setStyleSheet("font-size: 20px; background: transparent; border: none;")
        user_bar.addWidget(user_icon)

        user_name = QLabel(self.state.get_display_name())
        user_name.setStyleSheet("color: white; font-size: 13px; background: transparent; border: none;")
        user_bar.addWidget(user_name)
        user_bar.addStretch()

        logout_btn = QPushButton("⏻  Power")
        logout_btn.setFixedSize(90, 30)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet("""
            QPushButton {
                background: rgba(200,0,0,0.5);
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 12px;
            }
            QPushButton:hover { background: rgba(200,0,0,0.8); }
        """)
        logout_btn.clicked.connect(self._power)
        user_bar.addWidget(logout_btn)

        layout.addLayout(user_bar)

    def _make_app_btn(self, icon, name, action):
        btn = QPushButton(f"{icon}\n{name}")
        btn.setFixedSize(100, 70)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.06);
                color: white;
                border: 1px solid rgba(255,255,255,0.07);
                border-radius: 10px;
                font-size: 11px;
                padding: 6px;
            }
            QPushButton:hover {
                background: rgba(0,120,212,0.35);
                border-color: rgba(0,120,212,0.5);
            }
        """)
        btn.clicked.connect(lambda: self.app_launched.emit(action))
        return btn

    def _power(self):
        self.close()
        # Find desktop parent
        p = self.parent()
        while p and not hasattr(p, 'show_power_menu'):
            p = p.parent()
        if p:
            p.show_power_menu()
