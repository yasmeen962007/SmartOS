"""
SmartOS - Power Menu
Shutdown, Restart, Sleep, Lock Screen options with confirmation.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QGraphicsDropShadowEffect,
                              QApplication, QMessageBox)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QBrush


class PowerMenu(QDialog):
    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(360, 320)
        self._setup_ui()
        self._center_on_parent()

    def _center_on_parent(self):
        if self.parent():
            geo = self.parent().geometry()
            x = geo.x() + (geo.width() - self.width()) // 2
            y = geo.y() + (geo.height() - self.height()) // 2
            self.move(x, y)

    def _setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: rgba(10, 15, 30, 0.97);
                border-radius: 16px;
                border: 1px solid rgba(255,255,255,0.1);
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setColor(QColor(0, 0, 0, 200))
        shadow.setOffset(0, 8)
        card.setGraphicsEffect(shadow)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(10)

        title = QLabel("⏻  Power Options")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: white; font-size: 16px; font-weight: 600; letter-spacing: 1px;")
        layout.addWidget(title)

        subtitle = QLabel(f"Logged in as: {self.state.get_display_name()}")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 12px;")
        layout.addWidget(subtitle)

        layout.addSpacing(8)

        power_options = [
            ("⏻  Shut Down",    "#e74856", self._shutdown),
            ("↺   Restart",      "#0078D4", self._restart),
            ("🌙  Sleep",        "#8A2BE2", self._sleep),
            ("🔒  Lock Screen",  "#107C10", self._lock),
            ("🚪  Log Out",      "#555555", self._logout),
        ]

        for label, color, action in power_options:
            btn = QPushButton(label)
            btn.setFixedHeight(40)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: rgba(255,255,255,0.06);
                    color: white;
                    border: 1px solid rgba(255,255,255,0.08);
                    border-radius: 9px;
                    font-size: 14px;
                    text-align: left;
                    padding-left: 16px;
                }}
                QPushButton:hover {{
                    background: {color};
                    border-color: transparent;
                }}
            """)
            btn.clicked.connect(action)
            layout.addWidget(btn)

        layout.addSpacing(4)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(34)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet("""
            QPushButton { background: transparent; color: rgba(255,255,255,0.5); border: none; font-size: 13px; border-radius: 8px; }
            QPushButton:hover { color: white; background: rgba(255,255,255,0.07); }
        """)
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn)

        outer.addWidget(card)

    def _confirm(self, action_name):
        msg = QMessageBox(self)
        msg.setWindowTitle("Confirm")
        msg.setText(f"Are you sure you want to {action_name}?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setStyleSheet("""
            QMessageBox { background: #0d1a30; color: white; }
            QMessageBox QLabel { color: white; font-size: 13px; }
            QPushButton { background: #0078D4; color: white; border: none; border-radius: 6px; padding: 6px 20px; }
            QPushButton:hover { background: #006BBF; }
        """)
        return msg.exec() == QMessageBox.StandardButton.Yes

    def _shutdown(self):
        self.accept()
        if self._confirm("shut down"):
            self._show_shutdown_screen("Shutting down SmartOS...")
            QTimer.singleShot(2500, QApplication.instance().quit)

    def _restart(self):
        self.accept()
        if self._confirm("restart"):
            self._show_shutdown_screen("Restarting SmartOS...")
            def do_restart():
                for w in QApplication.instance().topLevelWidgets():
                    w.close()
                from boot_screen import BootScreen
                self.state.current_user = None
                boot = BootScreen(self.state)
                boot.show()
            QTimer.singleShot(2000, do_restart)

    def _sleep(self):
        self.accept()
        from lock_screen import LockScreen
        lock = LockScreen(self.state, sleep_mode=True)
        lock.show()

    def _lock(self):
        self.accept()
        from lock_screen import LockScreen
        lock = LockScreen(self.state, sleep_mode=False)
        lock.show()

    def _logout(self):
        self.accept()
        if self._confirm("log out"):
            self.state.current_user = None
            for w in QApplication.instance().topLevelWidgets():
                w.close()
            from login_screen import LoginScreen
            login = LoginScreen(self.state)
            login.show()

    def _show_shutdown_screen(self, message):
        screen = QDialog()
        screen.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        screen.setStyleSheet("background: black;")
        screen.showFullScreen()
        layout = QVBoxLayout(screen)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl = QLabel(message)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("color: white; font-size: 22px; font-weight: 300; letter-spacing: 3px;")
        layout.addWidget(lbl)
        icon = QLabel("⏻")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("font-size: 48px;")
        layout.addWidget(icon)
        screen.show()
