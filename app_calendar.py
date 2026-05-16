"""
SmartOS - Calendar Application
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QCalendarWidget, QTextEdit, QFrame)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QColor, QFont


class CalendarApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        self.calendar = QCalendarWidget()
        self.calendar.setStyleSheet("""
            QCalendarWidget {
                background: rgba(255,255,255,0.04);
                color: white;
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
            }
            QCalendarWidget QToolButton {
                color: white;
                background: transparent;
                border: none;
                font-size: 14px;
                padding: 4px;
                border-radius: 4px;
            }
            QCalendarWidget QToolButton:hover { background: rgba(0,120,212,0.4); }
            QCalendarWidget QAbstractItemView:enabled {
                color: white;
                background: transparent;
                selection-background-color: #0078D4;
                selection-color: white;
                font-size: 13px;
            }
            QCalendarWidget QWidget#qt_calendar_navigationbar {
                background: rgba(0,120,212,0.3);
                border-radius: 8px;
                padding: 4px;
            }
        """)
        layout.addWidget(self.calendar)

        today_lbl = QLabel(f"Today: {QDate.currentDate().toString('dddd, MMMM d, yyyy')}")
        today_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        today_lbl.setStyleSheet("color: #00BCF2; font-size: 13px;")
        layout.addWidget(today_lbl)
