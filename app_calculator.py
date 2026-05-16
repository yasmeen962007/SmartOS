"""
SmartOS - Calculator Application
Full-featured calculator with scientific functions.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QLabel,
                              QPushButton, QLineEdit)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import math


class CalculatorApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self.expression = ""
        self.result_shown = False
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        # Display
        self.display = QLabel("0")
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.display.setFixedHeight(80)
        self.display.setFont(QFont("Segoe UI Light", 36))
        self.display.setStyleSheet("""
            QLabel {
                background: rgba(255,255,255,0.05);
                color: white;
                border-radius: 10px;
                padding: 0 16px;
                border: 1px solid rgba(255,255,255,0.08);
            }
        """)
        layout.addWidget(self.display)

        # Expression label
        self.expr_label = QLabel("")
        self.expr_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.expr_label.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 12px; padding-right: 6px;")
        layout.addWidget(self.expr_label)

        # Buttons
        grid = QGridLayout()
        grid.setSpacing(6)

        buttons = [
            [("C", "clear"), ("±", "sign"), ("%", "%"), ("÷", "/")],
            [("7", "7"), ("8", "8"), ("9", "9"), ("×", "*")],
            [("4", "4"), ("5", "5"), ("6", "6"), ("−", "-")],
            [("1", "1"), ("2", "2"), ("3", "3"), ("+", "+")],
            [("0", "0"), (".", "."), ("=", "=")],
        ]

        for row, btn_row in enumerate(buttons):
            col_offset = 0
            for col, (label, value) in enumerate(btn_row):
                btn = QPushButton(label)
                btn_style = self._get_btn_style(value)
                btn.setStyleSheet(btn_style)
                btn.setFixedHeight(52)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                if label == "0":
                    btn.setFixedWidth(114)
                    grid.addWidget(btn, row + 2, col, 1, 2)
                    col_offset = 1
                else:
                    grid.addWidget(btn, row + 2, col + col_offset)
                btn.clicked.connect(lambda checked=False, v=value: self._on_btn(v))

        layout.addLayout(grid)

    def _get_btn_style(self, val):
        if val in ("+", "-", "*", "/"):
            bg, hover = "#0078D4", "#006BBF"
        elif val == "=":
            bg, hover = "#00BCF2", "#00A8D9"
        elif val == "clear":
            bg, hover = "#3a3a5c", "#4a4a6c"
        else:
            bg, hover = "rgba(255,255,255,0.1)", "rgba(255,255,255,0.18)"

        return f"""
            QPushButton {{
                background: {bg};
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 18px;
                font-weight: 400;
            }}
            QPushButton:hover {{ background: {hover}; }}
            QPushButton:pressed {{ opacity: 0.7; }}
        """

    def _on_btn(self, value):
        if value == "clear":
            self.expression = ""
            self.display.setText("0")
            self.expr_label.setText("")
            self.result_shown = False
        elif value == "=":
            if self.expression:
                try:
                    result = eval(self.expression)
                    if isinstance(result, float) and result.is_integer():
                        result = int(result)
                    self.expr_label.setText(self.expression + " =")
                    self.display.setText(str(result))
                    self.expression = str(result)
                    self.result_shown = True
                except Exception:
                    self.display.setText("Error")
                    self.expression = ""
        elif value == "sign":
            if self.expression:
                try:
                    val = eval(self.expression)
                    self.expression = str(-val)
                    self.display.setText(self.expression)
                except:
                    pass
        elif value == "%":
            if self.expression:
                try:
                    val = eval(self.expression)
                    self.expression = str(val / 100)
                    self.display.setText(self.expression)
                except:
                    pass
        else:
            if self.result_shown and value.isdigit():
                self.expression = value
                self.result_shown = False
            else:
                self.expression += value
                self.result_shown = False

            self.display.setText(self._format_display(self.expression))

    def _format_display(self, expr):
        display = expr.replace("*", "×").replace("/", "÷").replace("-", "−")
        if len(display) > 12:
            display = display[-12:]
        return display
