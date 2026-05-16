"""
SmartOS - Lock Screen
Secure lock screen with password unlock and sleep mode.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QLineEdit, QPushButton, QFrame,
                              QGraphicsDropShadowEffect, QApplication)
from PyQt6.QtCore import Qt, QTimer, QTime, QDate
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QFont


class LockScreen(QWidget):
    def __init__(self, state, sleep_mode=False):
        super().__init__()
        self.state = state
        self.sleep_mode = sleep_mode
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.showFullScreen()
        self._setup_ui()
        if sleep_mode:
            self._enter_sleep()
        self._start_clock()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Sleep overlay (hidden unless sleep mode)
        self.sleep_overlay = QWidget(self)
        self.sleep_overlay.setStyleSheet("background: black;")
        self.sleep_overlay.setGeometry(self.rect())
        self.sleep_overlay.hide()
        self.sleep_overlay.mousePressEvent = lambda e: self._wake()

        layout.addStretch(2)

        # Clock
        self.clock_label = QLabel("")
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clock_label.setFont(QFont("Segoe UI Light", 72))
        self.clock_label.setStyleSheet("color: white; background: transparent; text-shadow: 0 2px 20px rgba(0,0,0,0.5);")
        layout.addWidget(self.clock_label)

        self.date_label = QLabel("")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_label.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 18px; font-weight: 300; letter-spacing: 2px;")
        layout.addWidget(self.date_label)

        layout.addStretch(1)

        # Unlock card
        card = QFrame()
        card.setFixedSize(340, 220)
        card.setStyleSheet("""
            QFrame {
                background: rgba(10, 18, 40, 0.88);
                border-radius: 18px;
                border: 1px solid rgba(255,255,255,0.1);
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(50)
        shadow.setColor(QColor(0, 0, 0, 180))
        shadow.setOffset(0, 8)
        card.setGraphicsEffect(shadow)

        card_lay = QVBoxLayout(card)
        card_lay.setContentsMargins(30, 24, 30, 24)
        card_lay.setSpacing(12)

        avatar = QLabel("🔒")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet("font-size: 32px; background: transparent; border: none;")
        card_lay.addWidget(avatar)

        user_lbl = QLabel(self.state.get_display_name())
        user_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        user_lbl.setStyleSheet("color: white; font-size: 15px; font-weight: 500; background: transparent; border: none;")
        card_lay.addWidget(user_lbl)

        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setPlaceholderText("Enter password to unlock...")
        self.pass_input.setFixedHeight(40)
        self.pass_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pass_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.08);
                color: white;
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 10px;
                padding: 0 14px;
                font-size: 13px;
            }
            QLineEdit:focus { border-color: #0078D4; background: rgba(0,120,212,0.1); }
        """)
        self.pass_input.returnPressed.connect(self._try_unlock)
        card_lay.addWidget(self.pass_input)

        unlock_btn = QPushButton("Unlock →")
        unlock_btn.setFixedHeight(36)
        unlock_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        unlock_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0078D4,stop:1 #00BCF2);
                color: white;
                border: none;
                border-radius: 9px;
                font-size: 14px;
                font-weight: 500;
            }
            QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #006BBF,stop:1 #00A8D9); }
        """)
        unlock_btn.clicked.connect(self._try_unlock)
        card_lay.addWidget(unlock_btn)

        self.error_lbl = QLabel("")
        self.error_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.error_lbl.setStyleSheet("color: #FF4444; font-size: 11px; background: transparent; border: none;")
        card_lay.addWidget(self.error_lbl)

        container = QHBoxLayout()
        container.addStretch()
        container.addWidget(card)
        container.addStretch()
        layout.addLayout(container)

        layout.addStretch(2)

    def _try_unlock(self):
        pw = self.pass_input.text()
        user = self.state.users.get(self.state.current_user, {})
        if user.get("password") == pw:
            self.close()
        else:
            self.error_lbl.setText("❌  Incorrect password")
            self.pass_input.clear()
            QTimer.singleShot(2000, lambda: self.error_lbl.setText(""))

    def _enter_sleep(self):
        self.sleep_overlay.setGeometry(self.rect())
        self.sleep_overlay.raise_()
        self.sleep_overlay.show()

    def _wake(self):
        self.sleep_overlay.hide()
        self.pass_input.setFocus()

    def _start_clock(self):
        self._update_clock()
        t = QTimer(self)
        t.timeout.connect(self._update_clock)
        t.start(1000)

    def _update_clock(self):
        now = QTime.currentTime()
        date = QDate.currentDate()
        self.clock_label.setText(now.toString("hh:mm"))
        self.date_label.setText(date.toString("dddd, MMMM d"))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        from PyQt6.QtGui import QLinearGradient
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0, QColor("#0d1117"))
        grad.setColorAt(0.5, QColor("#0f2744"))
        grad.setColorAt(1, QColor("#1a0a2e"))
        painter.fillRect(self.rect(), grad)
