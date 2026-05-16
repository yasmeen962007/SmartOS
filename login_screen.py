"""
SmartOS - Login Screen
Professional login UI with multi-user support.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QLineEdit, QPushButton, QFrame, QComboBox,
                              QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QTimer, QTime, QDate
from PyQt6.QtGui import QPainter, QLinearGradient, QColor, QFont, QPen, QBrush


class LoginScreen(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self.setWindowTitle("SmartOS - Login")
        self.setFixedSize(1024, 768)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self._setup_ui()
        self._start_clock()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Clock at top
        top_bar = QWidget()
        top_bar.setFixedHeight(60)
        top_bar.setStyleSheet("background: transparent;")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(30, 10, 30, 10)

        top_layout.addStretch()
        self.clock_label = QLabel("")
        self.clock_label.setStyleSheet("color: white; font-size: 20px; font-weight: 300;")
        top_layout.addWidget(self.clock_label)
        layout.addWidget(top_bar)

        layout.addStretch()

        # Center login card
        card_container = QHBoxLayout()
        card_container.addStretch()

        card = QFrame()
        card.setFixedSize(420, 480)
        card.setStyleSheet("""
            QFrame {
                background: rgba(15, 25, 50, 0.85);
                border-radius: 20px;
                border: 1px solid rgba(255,255,255,0.1);
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(60)
        shadow.setColor(QColor(0, 0, 0, 180))
        shadow.setOffset(0, 10)
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(45, 40, 45, 40)
        card_layout.setSpacing(14)

        # Avatar
        avatar = QLabel("👤")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet("font-size: 56px; background: transparent; border: none;")
        card_layout.addWidget(avatar)

        # Title
        title = QLabel("SmartOS")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: white; font-size: 26px; font-weight: 300; letter-spacing: 4px; background: transparent; border: none;")
        card_layout.addWidget(title)

        card_layout.addSpacing(10)

        # User selector
        user_label = QLabel("Select User")
        user_label.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 11px; letter-spacing: 1px; background: transparent; border: none;")
        card_layout.addWidget(user_label)

        self.user_combo = QComboBox()
        for uname, udata in self.state.users.items():
            self.user_combo.addItem(f"  {udata['display']} ({uname})", uname)
        self.user_combo.setStyleSheet("""
            QComboBox {
                background: rgba(255,255,255,0.08);
                color: white;
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 13px;
            }
            QComboBox:hover { border-color: rgba(0,120,212,0.6); }
            QComboBox::drop-down { border: none; width: 30px; }
            QComboBox QAbstractItemView {
                background: #1a2744;
                color: white;
                selection-background-color: #0078D4;
                border: 1px solid rgba(255,255,255,0.1);
            }
        """)
        card_layout.addWidget(self.user_combo)

        # Password label
        pass_label = QLabel("Password")
        pass_label.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 11px; letter-spacing: 1px; background: transparent; border: none;")
        card_layout.addWidget(pass_label)

        # Password input
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter password...")
        self.password_input.setFixedHeight(44)
        self.password_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.08);
                color: white;
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 8px;
                padding: 0 14px;
                font-size: 14px;
            }
            QLineEdit:focus { border-color: #0078D4; background: rgba(0,120,212,0.1); }
        """)
        self.password_input.returnPressed.connect(self._do_login)
        card_layout.addWidget(self.password_input)

        # Error label
        self.error_label = QLabel("")
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.error_label.setStyleSheet("color: #FF4444; font-size: 12px; background: transparent; border: none;")
        card_layout.addWidget(self.error_label)

        card_layout.addStretch()

        # Login button
        self.login_btn = QPushButton("Sign In →")
        self.login_btn.setFixedHeight(46)
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0078D4,stop:1 #00BCF2);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: 500;
                letter-spacing: 1px;
            }
            QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #006BBF,stop:1 #00A8D9); }
            QPushButton:pressed { background: #005A9E; }
        """)
        self.login_btn.clicked.connect(self._do_login)
        card_layout.addWidget(self.login_btn)

        card_container.addWidget(card)
        card_container.addStretch()

        layout.addLayout(card_container)
        layout.addStretch()

        # Bottom hint
        hint = QLabel("SmartOS v1.0  •  University Edition")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet("color: rgba(255,255,255,0.25); font-size: 11px;")
        layout.addWidget(hint)
        layout.addSpacing(20)

    def _start_clock(self):
        self._update_clock()
        t = QTimer(self)
        t.timeout.connect(self._update_clock)
        t.start(1000)

    def _update_clock(self):
        now = QTime.currentTime()
        date = QDate.currentDate()
        self.clock_label.setText(
            f"{date.toString('dddd, MMMM d, yyyy')}   {now.toString('hh:mm:ss AP')}"
        )

    def _do_login(self):
        username = self.user_combo.currentData()
        password = self.password_input.text()
        if self.state.authenticate(username, password):
            self._go_to_desktop()
        else:
            self.error_label.setText("❌  Incorrect password. Please try again.")
            self.password_input.clear()
            QTimer.singleShot(2500, lambda: self.error_label.setText(""))

    def _go_to_desktop(self):
        from desktop import Desktop
        self.desktop = Desktop(self.state)
        self.desktop.show()
        self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        grad = QLinearGradient(0, 0, self.width(), self.height())
        grad.setColorAt(0, QColor("#0d1117"))
        grad.setColorAt(0.4, QColor("#0f2744"))
        grad.setColorAt(1, QColor("#1a0a2e"))
        painter.fillRect(self.rect(), grad)
        # Soft glow
        painter.setBrush(QBrush(QColor(0, 120, 212, 18)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(200, 150, 600, 500)
