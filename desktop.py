"""
SmartOS - Desktop Environment
Full OS-like desktop with taskbar, start menu, icons, clock, and window management.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QScrollArea, QLineEdit,
                              QMenu, QInputDialog, QMessageBox, QGridLayout,
                              QSizePolicy, QGraphicsDropShadowEffect, QApplication)
from PyQt6.QtCore import Qt, QTimer, QTime, QDate, QPoint, QRect, QSize, pyqtSignal
from PyQt6.QtGui import (QPainter, QLinearGradient, QRadialGradient, QColor,
                          QFont, QPen, QBrush, QIcon, QCursor)

WALLPAPERS = {
    "gradient_blue": [QColor("#0d1117"), QColor("#0f2744"), QColor("#0d1b2e")],
    "gradient_purple": [QColor("#1a0a2e"), QColor("#2d1b4e"), QColor("#1a0a2e")],
    "gradient_green": [QColor("#0a1f0a"), QColor("#0d3320"), QColor("#0a1a0a")],
    "gradient_dark": [QColor("#0a0a0a"), QColor("#1a1a1a"), QColor("#0a0a0a")],
    "gradient_sunset": [QColor("#1a0808"), QColor("#2e1a0a"), QColor("#1a0808")],
}


class DesktopIcon(QWidget):
    double_clicked = pyqtSignal(dict)
    right_clicked = pyqtSignal(dict, QPoint)

    def __init__(self, item, parent=None):
        super().__init__(parent)
        self.item = item
        self.selected = False
        self.setFixedSize(80, 90)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 6, 4, 4)
        layout.setSpacing(3)

        self.icon_label = QLabel(self.item.get("icon", "📄"))
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("font-size: 28px; background: transparent; border: none;")
        layout.addWidget(self.icon_label)

        self.name_label = QLabel(self.item.get("name", "Item"))
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setWordWrap(True)
        self.name_label.setStyleSheet(
            "color: white; font-size: 11px; background: transparent; "
            "border: none; text-shadow: 1px 1px 3px rgba(0,0,0,0.9);"
        )
        layout.addWidget(self.name_label)

    def mouseDoubleClickEvent(self, e):
        self.double_clicked.emit(self.item)

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.selected = True
            self.update()
        elif e.button() == Qt.MouseButton.RightButton:
            self.right_clicked.emit(self.item, self.mapToGlobal(e.pos()))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.selected:
            painter.setBrush(QBrush(QColor(0, 120, 212, 60)))
            painter.setPen(QPen(QColor(0, 188, 242, 120), 1))
            painter.drawRoundedRect(1, 1, self.width()-2, self.height()-2, 6, 6)
        super().paintEvent(event)

    def mouseReleaseEvent(self, e):
        self.selected = False
        self.update()


class Taskbar(QWidget):
    def __init__(self, state, desktop):
        super().__init__(desktop)
        self.state = state
        self.desktop = desktop
        self.setFixedHeight(48)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(4)

        # Start button
        self.start_btn = QPushButton("⊞  Start")
        self.start_btn.setFixedSize(100, 36)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.setStyleSheet(self._btn_style("#0078D4", "#006BBF"))
        self.start_btn.clicked.connect(self.desktop.toggle_start_menu)
        layout.addWidget(self.start_btn)

        # Search bar
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  Search...")
        self.search.setFixedSize(200, 34)
        self.search.setStyleSheet("""
            QLineEdit {
                background: rgba(255,255,255,0.1);
                color: white;
                border: 1px solid rgba(255,255,255,0.15);
                border-radius: 17px;
                padding: 0 14px;
                font-size: 12px;
            }
            QLineEdit:focus { border-color: #0078D4; background: rgba(0,120,212,0.15); }
        """)
        layout.addWidget(self.search)

        layout.addStretch()

        # Open app buttons container
        self.app_bar = QHBoxLayout()
        self.app_bar.setSpacing(2)
        layout.addLayout(self.app_bar)

        layout.addStretch()

        # WiFi
        self.wifi_btn = QPushButton("📶")
        self.wifi_btn.setFixedSize(36, 34)
        self.wifi_btn.setStyleSheet(self._icon_btn_style())
        self.wifi_btn.setToolTip("WiFi: Connected")
        self.wifi_btn.clicked.connect(self.desktop.show_wifi_manager)
        layout.addWidget(self.wifi_btn)

        # Volume
        self.vol_btn = QPushButton("🔊")
        self.vol_btn.setFixedSize(36, 34)
        self.vol_btn.setStyleSheet(self._icon_btn_style())
        self.vol_btn.setToolTip(f"Volume: {self.state.volume}%")
        layout.addWidget(self.vol_btn)

        # Notifications
        self.notif_btn = QPushButton("🔔")
        self.notif_btn.setFixedSize(36, 34)
        self.notif_btn.setStyleSheet(self._icon_btn_style())
        self.notif_btn.clicked.connect(self.desktop.show_notifications)
        layout.addWidget(self.notif_btn)

        # Power button
        self.power_btn = QPushButton("⏻")
        self.power_btn.setFixedSize(36, 34)
        self.power_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.power_btn.setStyleSheet(self._icon_btn_style(hover="#c00"))
        self.power_btn.clicked.connect(self.desktop.show_power_menu)
        layout.addWidget(self.power_btn)

        # Clock
        self.clock_label = QLabel("")
        self.clock_label.setStyleSheet("color: white; font-size: 12px; min-width: 70px; text-align: center;")
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.clock_label)

        self._update_clock()
        t = QTimer(self)
        t.timeout.connect(self._update_clock)
        t.start(1000)

    def _update_clock(self):
        now = QTime.currentTime()
        date = QDate.currentDate()
        self.clock_label.setText(f"{now.toString('hh:mm AP')}\n{date.toString('MM/dd')}")

    def add_app_button(self, name, pid, callback):
        btn = QPushButton(f"  {name}")
        btn.setFixedSize(130, 34)
        btn.setStyleSheet(self._btn_style("rgba(255,255,255,0.12)", "rgba(255,255,255,0.2)"))
        btn.clicked.connect(callback)
        btn.setProperty("pid", pid)
        self.app_bar.addWidget(btn)
        return btn

    def remove_app_button(self, pid):
        for i in range(self.app_bar.count()):
            w = self.app_bar.itemAt(i).widget()
            if w and w.property("pid") == pid:
                self.app_bar.removeWidget(w)
                w.deleteLater()
                break

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(10, 15, 30, 220))
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1))
        painter.drawLine(0, 0, self.width(), 0)

    def _btn_style(self, bg, hover_bg):
        return f"""
            QPushButton {{
                background: {bg};
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                padding: 0 8px;
            }}
            QPushButton:hover {{ background: {hover_bg}; }}
        """

    def _icon_btn_style(self, hover="#0078D4"):
        return f"""
            QPushButton {{
                background: transparent;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 16px;
            }}
            QPushButton:hover {{ background: {hover}; }}
        """


class Desktop(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self.setWindowTitle("SmartOS")
        self.setMinimumSize(1280, 800)
        self.showMaximized()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)

        self.start_menu_visible = False
        self.start_menu_widget = None
        self.notification_panel = None

        self._setup_ui()
        self._load_desktop_icons()
        self.state.add_notification("Welcome to SmartOS!", "🖥️")

    def _setup_ui(self):
        # Main layout: desktop area + taskbar
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Desktop area (takes all space above taskbar)
        self.desktop_area = QWidget()
        self.desktop_area.setObjectName("desktopArea")
        self.desktop_area.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        main_layout.addWidget(self.desktop_area, 1)

        # Icon grid on desktop
        self.icon_grid = QGridLayout(self.desktop_area)
        self.icon_grid.setContentsMargins(20, 20, 20, 20)
        self.icon_grid.setSpacing(10)
        self.icon_grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        # Taskbar
        self.taskbar = Taskbar(self.state, self)
        main_layout.addWidget(self.taskbar)

    def _load_desktop_icons(self):
        # Clear existing
        while self.icon_grid.count():
            item = self.icon_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        cols = 2
        for i, item in enumerate(self.state.desktop_items):
            icon_widget = DesktopIcon(item, self.desktop_area)
            icon_widget.double_clicked.connect(self._on_icon_double_click)
            icon_widget.right_clicked.connect(self._on_icon_right_click)
            row, col = divmod(i, cols)
            self.icon_grid.addWidget(icon_widget, row, col)

    def _on_icon_double_click(self, item):
        action = item.get("action", "")
        self._launch_action(action)

    def _on_icon_right_click(self, item, pos):
        menu = QMenu(self)
        menu.setStyleSheet(self._menu_style())
        menu.addAction(f"Open {item['name']}", lambda: self._launch_action(item.get("action", "")))
        menu.addSeparator()
        if item["type"] not in ("system",):
            menu.addAction("Rename", lambda: self._rename_desktop_item(item))
            menu.addAction("Delete", lambda: self._delete_desktop_item(item))
        menu.exec(pos)

    def _rename_desktop_item(self, item):
        new_name, ok = QInputDialog.getText(self, "Rename", "Enter new name:", text=item["name"])
        if ok and new_name.strip():
            item["name"] = new_name.strip()
            self._load_desktop_icons()

    def _delete_desktop_item(self, item):
        self.state.delete_to_recycle(item["name"], item)
        if item in self.state.desktop_items:
            self.state.desktop_items.remove(item)
        self._load_desktop_icons()

    def _launch_action(self, action):
        if action == "file_manager":
            self.open_app("File Manager", "file_manager")
        elif action == "terminal":
            self.open_app("Terminal", "terminal")
        elif action == "text_editor":
            self.open_app("Text Editor", "text_editor")
        elif action == "calculator":
            self.open_app("Calculator", "calculator")
        elif action == "settings":
            self.open_app("Settings", "settings")
        elif action == "recycle_bin":
            self.open_app("Recycle Bin", "recycle_bin")
        elif action.startswith("folder:"):
            folder = action.split(":")[1]
            self.open_app(f"📁 {folder}", "file_manager", folder)
        elif action == "task_manager":
            self.open_app("Task Manager", "task_manager")
        elif action == "browser":
            self.open_app("Browser", "browser")
        elif action == "paint":
            self.open_app("Paint", "paint")
        elif action == "calendar":
            self.open_app("Calendar", "calendar")
        elif action == "notes":
            self.open_app("Notes", "notes")
        elif action == "about":
            self.open_app("About SmartOS", "about")
        elif action == "io_devices":
            self.open_app("I/O Devices", "io_devices")
        elif action == "wifi":
            self.open_app("WiFi Manager", "wifi")

    def open_app(self, name, app_type, extra=None):
        from app_window import AppWindow
        win = AppWindow(name, app_type, self.state, self, extra)
        win.setParent(self, Qt.WindowType.Window)
        pid = self.state.add_process(name, 128)
        win.pid = pid

        def on_close():
            self.state.remove_process(pid)
            self.taskbar.remove_app_button(pid)
            if name in self.state.open_windows:
                del self.state.open_windows[name]

        win.closed.connect(on_close)
        btn = self.taskbar.add_app_button(name, pid, lambda checked=False, w=win: w.raise_() or w.showNormal())
        win.show()
        win.raise_()
        self.state.open_windows[name] = win
        return win

    def contextMenuEvent(self, event):
        # Only show desktop context menu if not clicking on a child widget
        menu = QMenu(self)
        menu.setStyleSheet(self._menu_style())

        new_menu = menu.addMenu("  📄 New")
        new_menu.setStyleSheet(self._menu_style())
        new_menu.addAction("  File", self._create_new_file)
        new_menu.addAction("  Folder", self._create_new_folder)
        menu.addAction("  🔄 Refresh", self._load_desktop_icons)
        menu.addSeparator()
        if self.state.clipboard:
            menu.addAction("  📋 Paste", self._paste_item)
        menu.addAction("  ⚙️ Display Settings", lambda: self.open_app("Settings", "settings"))
        menu.exec(event.globalPos())

    def _create_new_file(self):
        name, ok = QInputDialog.getText(self, "New File", "File name:")
        if ok and name.strip():
            fn = name.strip()
            if not fn.endswith(".txt"):
                fn += ".txt"
            self.state.desktop_items.append({"name": fn, "icon": "📄", "type": "file", "action": "text_editor"})
            self._load_desktop_icons()

    def _create_new_folder(self):
        name, ok = QInputDialog.getText(self, "New Folder", "Folder name:")
        if ok and name.strip():
            self.state.desktop_items.append({"name": name.strip(), "icon": "📁", "type": "folder", "action": f"folder:{name.strip()}"})
            self.state.fs[name.strip()] = {"type": "folder", "children": {}}
            self._load_desktop_icons()

    def _paste_item(self):
        if self.state.clipboard:
            self.state.desktop_items.append(self.state.clipboard.copy())
            self._load_desktop_icons()

    def toggle_start_menu(self):
        if self.start_menu_visible and self.start_menu_widget:
            self.start_menu_widget.hide()
            self.start_menu_widget = None
            self.start_menu_visible = False
        else:
            self._show_start_menu()

    def _show_start_menu(self):
        from start_menu import StartMenu
        self.start_menu_widget = StartMenu(self.state, self)
        taskbar_h = self.taskbar.height()
        w = 360
        h = 500
        x = 8
        y = self.height() - taskbar_h - h
        self.start_menu_widget.setGeometry(x, y, w, h)
        self.start_menu_widget.show()
        self.start_menu_widget.raise_()
        self.start_menu_widget.app_launched.connect(lambda action: (self._launch_action(action), self.toggle_start_menu()))
        self.start_menu_visible = True

    def show_power_menu(self):
        from power_menu import PowerMenu
        pm = PowerMenu(self.state, self)
        pm.exec()

    def show_wifi_manager(self):
        self.open_app("WiFi Manager", "wifi")

    def show_notifications(self):
        from notification_panel import NotificationPanel
        if self.notification_panel and self.notification_panel.isVisible():
            self.notification_panel.close()
            return
        self.notification_panel = NotificationPanel(self.state, self)
        taskbar_h = self.taskbar.height()
        w, h = 320, 400
        x = self.width() - w - 10
        y = self.height() - taskbar_h - h - 10
        self.notification_panel.setGeometry(x, y, w, h)
        self.notification_panel.show()
        self.notification_panel.raise_()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        colors = WALLPAPERS.get(self.state.wallpaper, WALLPAPERS["gradient_blue"])
        grad = QLinearGradient(0, 0, self.width(), self.height())
        n = len(colors)
        for i, c in enumerate(colors):
            grad.setColorAt(i / max(n - 1, 1), c)
        painter.fillRect(self.rect(), grad)

    def _menu_style(self):
        return """
            QMenu {
                background: rgba(15,25,50,0.96);
                color: white;
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 10px;
                padding: 6px;
                font-size: 13px;
            }
            QMenu::item { padding: 7px 22px 7px 12px; border-radius: 6px; }
            QMenu::item:selected { background: rgba(0,120,212,0.6); }
            QMenu::separator { height: 1px; background: rgba(255,255,255,0.1); margin: 4px 0; }
        """
