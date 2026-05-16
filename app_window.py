"""
SmartOS - App Window
Base window container for all SmartOS applications.
Provides title bar, minimize/maximize/close, and loads the correct app widget.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush


APP_COLORS = {
    "terminal":     "#1a2744",
    "file_manager": "#162030",
    "text_editor":  "#1e1e2e",
    "calculator":   "#1a1a2e",
    "settings":     "#0f1a30",
    "task_manager": "#0f2010",
    "recycle_bin":  "#2a1a10",
    "browser":      "#0f1a2a",
    "paint":        "#1a1a1a",
    "calendar":     "#0d1a30",
    "notes":        "#1a1e0f",
    "about":        "#0d1020",
    "io_devices":   "#1a1030",
    "wifi":         "#0f1a20",
}

DEFAULT_SIZES = {
    "terminal":     (700, 450),
    "file_manager": (820, 520),
    "text_editor":  (700, 480),
    "calculator":   (320, 480),
    "settings":     (660, 520),
    "task_manager": (680, 440),
    "recycle_bin":  (500, 380),
    "browser":      (900, 600),
    "paint":        (800, 560),
    "calendar":     (500, 440),
    "notes":        (460, 380),
    "about":        (480, 360),
    "io_devices":   (540, 420),
    "wifi":         (400, 360),
}


class AppWindow(QWidget):
    closed = pyqtSignal()

    def __init__(self, title, app_type, state, desktop, extra=None):
        super().__init__(desktop, Qt.WindowType.Window)
        self.title = title
        self.app_type = app_type
        self.state = state
        self.desktop = desktop
        self.extra = extra
        self.pid = None
        self._drag_pos = None
        self._maximized = False
        self._restore_geo = None
        self._closed_notified = False

        w, h = DEFAULT_SIZES.get(app_type, (640, 480))
        self.resize(w, h)
        # Center in desktop
        dg = desktop.geometry()
        self.move((dg.width() - w) // 2, (dg.height() - h) // 2 - 30)

        self.setWindowTitle(self.title)
        self.setWindowFlags(Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Content area
        self.content = QWidget()
        self.content.setStyleSheet(f"background: {APP_COLORS.get(self.app_type, '#1a2030')};")
        layout.addWidget(self.content, 1)

        self._load_app()

        # Window border
        self.setStyleSheet(f"""
            AppWindow {{
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 10px;
            }}
        """)

    def _load_app(self):
        from apps import get_app_widget
        app_widget = get_app_widget(self.app_type, self.state, self.desktop, self.extra)
        if app_widget:
            content_layout = QVBoxLayout(self.content)
            content_layout.setContentsMargins(0, 0, 0, 0)
            content_layout.addWidget(app_widget)

    def _minimize(self):
        self.showMinimized()

    def _toggle_max(self):
        if self._maximized:
            if self._restore_geo:
                self.setGeometry(self._restore_geo)
            self._maximized = False
        else:
            self._restore_geo = self.geometry()
            dg = self.desktop.geometry()
            tb_h = self.desktop.taskbar.height()
            self.setGeometry(0, 0, dg.width(), dg.height() - tb_h)
            self._maximized = True

    def _close(self):
        self.close()

    def closeEvent(self, event):
        if not self._closed_notified:
            self._closed_notified = True
            self.closed.emit()
        super().closeEvent(event)

    # Native window frame handles dragging/resizing now.
    def mousePressEvent(self, e):
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        super().mouseReleaseEvent(e)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        bg = QColor(APP_COLORS.get(self.app_type, "#1a2030"))
        painter.setBrush(QBrush(bg))
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1))
        painter.drawRoundedRect(0, 0, self.width()-1, self.height()-1, 10, 10)
