"""
SmartOS - Paint Application
Simple drawing app with brush, shapes, colors, and eraser.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QSlider, QColorDialog, QFrame)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QPainter, QColor, QPen, QPixmap, QBrush


class PaintCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(600, 400)
        self.pixmap = QPixmap(800, 600)
        self.pixmap.fill(QColor("white"))
        self.last_point = None
        self.pen_color = QColor("#000000")
        self.pen_size = 4
        self.tool = "brush"  # brush, eraser, line
        self.setCursor(Qt.CursorShape.CrossCursor)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.last_point = e.pos()

    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.MouseButton.LeftButton and self.last_point:
            painter = QPainter(self.pixmap)
            if self.tool == "eraser":
                painter.setPen(QPen(QColor("white"), self.pen_size * 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            else:
                painter.setPen(QPen(self.pen_color, self.pen_size, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(self.last_point, e.pos())
            self.last_point = e.pos()
            self.update()

    def mouseReleaseEvent(self, e):
        self.last_point = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.pixmap)

    def clear(self):
        self.pixmap.fill(QColor("white"))
        self.update()


class PaintApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Toolbar
        toolbar = QWidget()
        toolbar.setFixedHeight(50)
        toolbar.setStyleSheet("background: rgba(255,255,255,0.04); border-bottom: 1px solid rgba(255,255,255,0.08);")
        tb = QHBoxLayout(toolbar)
        tb.setContentsMargins(8, 6, 8, 6)
        tb.setSpacing(6)

        # Tools
        self.canvas = PaintCanvas()

        for icon, tool in [("✏️", "brush"), ("🧹", "eraser")]:
            btn = QPushButton(icon)
            btn.setFixedSize(36, 36)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton { background: rgba(255,255,255,0.08); color: white; border: none; border-radius: 6px; font-size: 17px; }
                QPushButton:hover { background: rgba(255,255,255,0.18); }
                QPushButton:pressed { background: #0078D4; }
            """)
            btn.clicked.connect(lambda c=False, t=tool: setattr(self.canvas, 'tool', t))
            tb.addWidget(btn)

        # Color picker
        self.color_preview = QPushButton()
        self.color_preview.setFixedSize(36, 36)
        self.color_preview.setStyleSheet("background: #000000; border-radius: 6px; border: 2px solid rgba(255,255,255,0.3);")
        self.color_preview.setCursor(Qt.CursorShape.PointingHandCursor)
        self.color_preview.clicked.connect(self._pick_color)
        tb.addWidget(self.color_preview)

        # Preset colors
        for color in ["#000000", "#ffffff", "#ff4444", "#44ff44", "#4444ff", "#ffff44", "#ff44ff", "#44ffff", "#ff8800", "#8800ff"]:
            btn = QPushButton()
            btn.setFixedSize(22, 22)
            btn.setStyleSheet(f"background: {color}; border-radius: 4px; border: 1px solid rgba(255,255,255,0.2);")
            btn.clicked.connect(lambda c=False, col=color: self._set_color(col))
            tb.addWidget(btn)

        tb.addStretch()

        # Size slider
        tb.addWidget(QLabel("Size:").setParent(toolbar) or QLabel("Size:", toolbar))
        self.size_label = QLabel("4px")
        self.size_label.setStyleSheet("color: rgba(255,255,255,0.7); font-size: 11px;")
        tb.addWidget(self.size_label)

        sld = QSlider(Qt.Orientation.Horizontal)
        sld.setRange(1, 30)
        sld.setValue(4)
        sld.setFixedWidth(80)
        sld.setStyleSheet("""
            QSlider::groove:horizontal { background: rgba(255,255,255,0.1); height: 4px; border-radius: 2px; }
            QSlider::handle:horizontal { background: #0078D4; width: 14px; height: 14px; border-radius: 7px; margin: -5px 0; }
        """)
        sld.valueChanged.connect(lambda v: (setattr(self.canvas, 'pen_size', v), self.size_label.setText(f"{v}px")))
        tb.addWidget(sld)

        # Clear
        clear_btn = QPushButton("🗑️ Clear")
        clear_btn.setFixedHeight(32)
        clear_btn.setStyleSheet("""
            QPushButton { background: rgba(200,0,0,0.3); color: white; border: none; border-radius: 6px; padding: 0 12px; font-size: 12px; }
            QPushButton:hover { background: rgba(200,0,0,0.6); }
        """)
        clear_btn.clicked.connect(self.canvas.clear)
        tb.addWidget(clear_btn)

        layout.addWidget(toolbar)
        layout.addWidget(self.canvas, 1)

    def _pick_color(self):
        color = QColorDialog.getColor(self.canvas.pen_color, self)
        if color.isValid():
            self.canvas.pen_color = color
            self.color_preview.setStyleSheet(f"background: {color.name()}; border-radius: 6px; border: 2px solid rgba(255,255,255,0.3);")

    def _set_color(self, hex_color):
        self.canvas.pen_color = QColor(hex_color)
        self.color_preview.setStyleSheet(f"background: {hex_color}; border-radius: 6px; border: 2px solid rgba(255,255,255,0.3);")
