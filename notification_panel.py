"""
SmartOS - Notification Panel
Slide-in notification center showing system messages.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QScrollArea,
                              QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QDate, QTime
from PyQt6.QtGui import QColor


class NotificationPanel(QWidget):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Popup)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 160))
        shadow.setOffset(-4, 0)
        self.setGraphicsEffect(shadow)
        self._setup_ui()

    def _setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: rgba(10, 15, 30, 0.97);
                border-radius: 14px;
                border: 1px solid rgba(255,255,255,0.1);
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("🔔  Notifications")
        title.setStyleSheet("color: white; font-size: 14px; font-weight: 600;")
        hdr.addWidget(title)
        hdr.addStretch()
        clear_btn = QPushButton("Clear All")
        clear_btn.setFixedHeight(26)
        clear_btn.setStyleSheet("""
            QPushButton { background: rgba(255,255,255,0.08); color: rgba(255,255,255,0.6); border: none; border-radius: 5px; font-size: 11px; padding: 0 10px; }
            QPushButton:hover { background: rgba(255,255,255,0.15); color: white; }
        """)
        clear_btn.clicked.connect(self._clear_all)
        hdr.addWidget(clear_btn)
        layout.addLayout(hdr)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: rgba(255,255,255,0.08); border: none; max-height: 1px;")
        layout.addWidget(sep)

        # Scrollable notifications
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.notif_widget = QWidget()
        self.notif_widget.setStyleSheet("background: transparent;")
        self.notif_layout = QVBoxLayout(self.notif_widget)
        self.notif_layout.setContentsMargins(0, 0, 0, 0)
        self.notif_layout.setSpacing(6)
        scroll.setWidget(self.notif_widget)
        layout.addWidget(scroll, 1)

        outer.addWidget(card)
        self._populate()

    def _populate(self):
        while self.notif_layout.count():
            item = self.notif_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        notifications = list(reversed(self.state.notifications))
        if not notifications:
            empty = QLabel("No notifications")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("color: rgba(255,255,255,0.3); font-size: 12px; padding: 20px;")
            self.notif_layout.addWidget(empty)
        else:
            for notif in notifications:
                card = self._make_notif_card(notif)
                self.notif_layout.addWidget(card)
        self.notif_layout.addStretch()

    def _make_notif_card(self, notif):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: rgba(255,255,255,0.05);
                border-radius: 8px;
                border: 1px solid rgba(255,255,255,0.07);
            }
        """)
        row = QHBoxLayout(card)
        row.setContentsMargins(10, 8, 10, 8)
        row.setSpacing(8)

        icon = QLabel(notif.get("icon", "ℹ️"))
        icon.setStyleSheet("font-size: 16px; background: transparent; border: none;")
        row.addWidget(icon)

        msg = QLabel(notif.get("msg", ""))
        msg.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 12px; background: transparent; border: none;")
        msg.setWordWrap(True)
        row.addWidget(msg, 1)

        return card

    def _clear_all(self):
        self.state.notifications.clear()
        self._populate()
