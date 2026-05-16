"""
SmartOS - Browser Application
Simulated web browser with navigation UI.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QLineEdit, QTextEdit, QFrame,
                              QScrollArea)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor


FAKE_PAGES = {
    "smartos.home": """
        <div style='padding:30px;'>
        <h1 style='color:#00BCF2;'>Welcome to SmartOS Browser</h1>
        <p style='color:#888;'>SmartOS v1.0 – University Edition</p>
        <hr style='border:1px solid #333;'/>
        <h3 style='color:#ccc;'>Bookmarks</h3>
        <ul style='color:#0af;'>
        <li>SmartOS Home</li>
        <li>Documentation</li>
        <li>Settings</li>
        </ul>
        </div>
    """,
    "google.com": "<div style='padding:30px;text-align:center;'><h1 style='color:#4285F4;font-size:60px;'>Google</h1><p style='color:#888;'>[Simulated - No real internet access]</p></div>",
    "wikipedia.org": "<div style='padding:30px;'><h1 style='color:#ccc;'>Wikipedia</h1><p style='color:#888;'>The Free Encyclopedia [Simulated]</p></div>",
}


class BrowserApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self.current_url = "smartos.home"
        self.history = []
        self._setup_ui()
        self._navigate("smartos.home")

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Nav bar
        nav = QWidget()
        nav.setFixedHeight(44)
        nav.setStyleSheet("background: rgba(255,255,255,0.04); border-bottom: 1px solid rgba(255,255,255,0.08);")
        nav_lay = QHBoxLayout(nav)
        nav_lay.setContentsMargins(8, 4, 8, 4)
        nav_lay.setSpacing(4)

        for icon, action in [("←", self._go_back), ("→", lambda: None), ("↺", self._refresh)]:
            btn = QPushButton(icon)
            btn.setFixedSize(32, 32)
            btn.clicked.connect(action)
            btn.setStyleSheet("""
                QPushButton { background: rgba(255,255,255,0.07); color: white; border: none; border-radius: 6px; font-size: 15px; }
                QPushButton:hover { background: rgba(255,255,255,0.14); }
            """)
            nav_lay.addWidget(btn)

        self.url_bar = QLineEdit(self.current_url)
        self.url_bar.setFixedHeight(32)
        self.url_bar.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.08);
                color: white;
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 16px;
                padding: 0 14px;
                font-size: 13px;
            }
            QLineEdit:focus { border-color: #0078D4; }
        """)
        self.url_bar.returnPressed.connect(lambda: self._navigate(self.url_bar.text().strip()))
        nav_lay.addWidget(self.url_bar, 1)

        go_btn = QPushButton("Go")
        go_btn.setFixedSize(40, 32)
        go_btn.setStyleSheet("""
            QPushButton { background: #0078D4; color: white; border: none; border-radius: 6px; font-size: 12px; }
            QPushButton:hover { background: #006BBF; }
        """)
        go_btn.clicked.connect(lambda: self._navigate(self.url_bar.text().strip()))
        nav_lay.addWidget(go_btn)

        layout.addWidget(nav)

        # Content
        self.content_area = QTextEdit()
        self.content_area.setReadOnly(True)
        self.content_area.setStyleSheet("background: #f5f5f5; color: #222; border: none; padding: 10px;")
        layout.addWidget(self.content_area, 1)

        # Status bar
        self.status = QLabel("  Ready")
        self.status.setFixedHeight(22)
        self.status.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 11px; background: rgba(0,0,0,0.2); padding: 0 10px;")
        layout.addWidget(self.status)

    def _navigate(self, url):
        if not url:
            return
        self.history.append(url)
        self.current_url = url
        self.url_bar.setText(url)
        self.status.setText(f"  Loading {url}...")

        page = FAKE_PAGES.get(url.lower())
        if page:
            self.content_area.setHtml(page)
        else:
            self.content_area.setHtml(f"""
                <div style='padding:30px;text-align:center;'>
                <h2 style='color:#666;'>🌐 {url}</h2>
                <p style='color:#888;'>This is a simulated browser. No real internet access.</p>
                <p style='color:#aaa;'>SmartOS Browser v1.0</p>
                </div>
            """)
        self.status.setText(f"  {url}")

    def _go_back(self):
        if len(self.history) > 1:
            self.history.pop()
            self._navigate(self.history[-1])

    def _refresh(self):
        self._navigate(self.current_url)
