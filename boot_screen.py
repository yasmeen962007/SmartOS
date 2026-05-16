"""
SmartOS - Boot Screen
Animated startup screen with logo, loading bar, and boot messages.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QProgressBar,
                              QApplication)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QFont, QPen

import time


BOOT_MESSAGES = [
    "[  0.000000] SmartOS kernel loading...",
    "[  0.124512] Initializing memory manager...",
    "[  0.248901] Loading device drivers...",
    "[  0.389233] Mounting file systems...",
    "[  0.512048] Starting process scheduler...",
    "[  0.634291] Initializing network stack...",
    "[  0.789023] Loading GUI subsystem...",
    "[  0.923411] Starting SmartOS Desktop Environment...",
    "[  1.104872] Loading user profiles...",
    "[  1.234001] System ready.",
]


class BootScreen(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self.message_index = 0
        self.progress_value = 0
        self.alpha = 255

        self.setWindowTitle("SmartOS")
        self.setFixedSize(1024, 768)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self._setup_ui()
        self._start_boot_sequence()

    def _setup_ui(self):
        self.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(80, 60, 80, 60)

        # Spacer
        layout.addStretch(2)

        # Logo
        logo_label = QLabel("SmartOS")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_font = QFont("Segoe UI", 64, QFont.Weight.Light)
        logo_label.setFont(logo_font)
        logo_label.setStyleSheet("color: white; letter-spacing: 8px;")
        layout.addWidget(logo_label)

        # Tagline
        tagline = QLabel("Your Intelligent Operating System")
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tagline.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 16px; letter-spacing: 3px; margin-bottom: 40px;")
        layout.addWidget(tagline)

        layout.addStretch(1)

        # Progress bar
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(4)
        self.progress.setStyleSheet("""
            QProgressBar {
                background: rgba(255,255,255,0.15);
                border: none;
                border-radius: 2px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0078D4, stop:1 #00BCF2);
                border-radius: 2px;
            }
        """)
        layout.addWidget(self.progress)

        layout.addSpacing(20)

        # Boot messages
        self.msg_label = QLabel("")
        self.msg_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.msg_label.setStyleSheet("color: rgba(255,255,255,0.45); font-family: 'Courier New'; font-size: 11px;")
        self.msg_label.setFixedHeight(18)
        layout.addWidget(self.msg_label)

        layout.addStretch(1)

        # Version
        ver = QLabel("SmartOS v1.0.0  |  University Edition")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ver.setStyleSheet("color: rgba(255,255,255,0.3); font-size: 10px;")
        layout.addWidget(ver)

    def _start_boot_sequence(self):
        self.boot_timer = QTimer(self)
        self.boot_timer.timeout.connect(self._boot_step)
        self.boot_timer.start(280)

    def _boot_step(self):
        if self.message_index < len(BOOT_MESSAGES):
            self.msg_label.setText(BOOT_MESSAGES[self.message_index])
            self.progress_value = int((self.message_index + 1) / len(BOOT_MESSAGES) * 100)
            self.progress.setValue(self.progress_value)
            self.message_index += 1
        else:
            self.boot_timer.stop()
            QTimer.singleShot(600, self._go_to_login)

    def _go_to_login(self):
        from login_screen import LoginScreen
        self.login = LoginScreen(self.state)
        self.login.show()
        self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Dark blue gradient background
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0, QColor("#0d1117"))
        grad.setColorAt(0.5, QColor("#0f2744"))
        grad.setColorAt(1, QColor("#0d1117"))
        painter.fillRect(self.rect(), grad)

        # Subtle grid dots
        painter.setPen(QPen(QColor(255, 255, 255, 12), 1))
        for x in range(0, self.width(), 40):
            for y in range(0, self.height(), 40):
                painter.drawPoint(x, y)
