"""
SmartOS - About Application
Displays system information and version details.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QProgressBar)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor, QLinearGradient
import random


class AboutApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self._setup_ui()
        self._start_anim()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 24, 30, 24)
        layout.setSpacing(14)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Logo
        logo = QLabel("SmartOS")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setFont(QFont("Segoe UI Light", 42))
        logo.setStyleSheet("color: white; letter-spacing: 8px;")
        layout.addWidget(logo)

        tagline = QLabel("Intelligent University OS Simulator")
        tagline.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tagline.setStyleSheet("color: rgba(255,255,255,0.45); font-size: 13px; letter-spacing: 2px;")
        layout.addWidget(tagline)

        layout.addSpacing(10)

        # Info cards
        info = [
            ("Version",     "SmartOS 1.0.0 University Edition"),
            ("Framework",   "Python 3.x + PyQt6"),
            ("Architecture","x86_64 (Simulated)"),
            ("Kernel",      "SmartOS Kernel 1.0"),
            ("Desktop",     "SmartOS Desktop Environment"),
            ("Total RAM",   f"{self.state.total_ram} MB (Simulated)"),
        ]

        for label, value in info:
            row = QFrame()
            row.setStyleSheet("background: rgba(255,255,255,0.04); border-radius: 8px; padding: 1px;")
            row_lay = QHBoxLayout(row)
            row_lay.setContentsMargins(14, 8, 14, 8)
            lbl = QLabel(label)
            lbl.setStyleSheet("color: rgba(255,255,255,0.45); font-size: 12px; min-width: 110px;")
            val = QLabel(value)
            val.setStyleSheet("color: white; font-size: 12px;")
            row_lay.addWidget(lbl)
            row_lay.addWidget(val)
            row_lay.addStretch()
            layout.addWidget(row)

        layout.addSpacing(8)

        # Live uptime / ram bar
        self.ram_bar = QProgressBar()
        self.ram_bar.setRange(0, self.state.total_ram)
        self.ram_bar.setValue(self.state.used_ram)
        self.ram_bar.setFixedHeight(8)
        self.ram_bar.setTextVisible(False)
        self.ram_bar.setStyleSheet("""
            QProgressBar { background: rgba(255,255,255,0.08); border-radius: 4px; border: none; }
            QProgressBar::chunk { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #0078D4,stop:1 #00BCF2); border-radius: 4px; }
        """)
        layout.addWidget(self.ram_bar)

        self.ram_label = QLabel()
        self.ram_label.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 11px;")
        layout.addWidget(self.ram_label)
        self._update_ram()

        layout.addStretch()

        # Copyright
        copy = QLabel("© 2026 SmartOS Project – University Edition\nBuilt with PyQt6 and ❤️")
        copy.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copy.setStyleSheet("color: rgba(255,255,255,0.25); font-size: 11px;")
        layout.addWidget(copy)

    def _update_ram(self):
        used = self.state.used_ram
        total = self.state.total_ram
        self.ram_bar.setValue(used)
        self.ram_label.setText(f"  RAM: {used} MB used of {total} MB")

    def _start_anim(self):
        t = QTimer(self)
        t.timeout.connect(self._update_ram)
        t.start(2000)
