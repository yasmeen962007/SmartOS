"""
SmartOS - I/O Devices Manager
Full Input/Output device manager with categories, status indicators,
device info, connect/disconnect, and activity simulation.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QScrollArea, QTabWidget,
                              QProgressBar, QGridLayout, QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPen, QBrush, QFont


# ── Device definitions ─────────────────────────────────────────────────────
INPUT_DEVICES = {
    "Keyboard":    {"icon": "⌨️",  "type": "USB HID",    "port": "USB 3.0", "driver": "HID Standard"},
    "Mouse":       {"icon": "🖱️",  "type": "USB HID",    "port": "USB 2.0", "driver": "HID Standard"},
    "Webcam":      {"icon": "📷",  "type": "USB Video",  "port": "USB 3.0", "driver": "UVC Driver"},
    "Microphone":  {"icon": "🎙️",  "type": "Audio In",   "port": "3.5mm",   "driver": "HD Audio"},
    "Scanner":     {"icon": "📠",  "type": "USB",        "port": "USB 2.0", "driver": "WIA Driver"},
    "Touchpad":    {"icon": "🖐️",  "type": "I2C HID",   "port": "Internal","driver": "Precision TD"},
}

OUTPUT_DEVICES = {
    "Monitor":     {"icon": "🖥️",  "type": "Display",    "port": "HDMI",    "driver": "GPU Display"},
    "Speaker":     {"icon": "🔊",  "type": "Audio Out",  "port": "3.5mm",   "driver": "HD Audio"},
    "Printer":     {"icon": "🖨️",  "type": "USB Print",  "port": "USB 2.0", "driver": "PCL Driver"},
    "USB Drive":   {"icon": "💾",  "type": "Mass Storage","port": "USB 3.0","driver": "USB MSC"},
    "HDMI Out":    {"icon": "📺",  "type": "Display",    "port": "HDMI 2.0","driver": "GPU Display"},
    "Headphones":  {"icon": "🎧",  "type": "Audio Out",  "port": "3.5mm",   "driver": "HD Audio"},
}

# Default connected state
DEFAULT_CONNECTED = {
    "Keyboard": True, "Mouse": True, "Webcam": False,
    "Microphone": True, "Scanner": False, "Touchpad": True,
    "Monitor": True, "Speaker": True, "Printer": False,
    "USB Drive": True, "HDMI Out": False, "Headphones": False,
}


class ActivityBar(QWidget):
    """Small animated activity indicator for connected devices."""
    def __init__(self, color="#00FF88", parent=None):
        super().__init__(parent)
        self.color = QColor(color)
        self.setFixedSize(48, 14)
        self._level = 0
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._bars = [0] * 8
        self._active = False

    def start(self):
        self._active = True
        self._timer.start(120)

    def stop(self):
        self._active = False
        self._timer.stop()
        self._bars = [0] * 8
        self.update()

    def _tick(self):
        import random
        self._bars = self._bars[1:] + [random.randint(2, 10)]
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        bar_w = 4
        gap = 2
        for i, h in enumerate(self._bars):
            x = i * (bar_w + gap)
            y = (self.height() - h) // 2
            painter.setBrush(QBrush(self.color if self._active else QColor(80, 80, 80)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(x, y, bar_w, h, 1, 1)


class DeviceCard(QFrame):
    def __init__(self, name, info, connected, on_toggle, parent=None):
        super().__init__(parent)
        self.name = name
        self.info = info
        self._connected = connected
        self._on_toggle = on_toggle
        self._setup()

    def _setup(self):
        self.setMinimumHeight(88)
        self._apply_style()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(14)

        # Big icon
        self.icon_lbl = QLabel(self.info["icon"])
        self.icon_lbl.setFixedSize(44, 44)
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_lbl.setStyleSheet(f"""
            background: {"rgba(0,120,212,0.18)" if self._connected else "rgba(255,255,255,0.06)"};
            border-radius: 10px;
            font-size: 22px;
            border: none;
        """)
        layout.addWidget(self.icon_lbl)

        # Info block
        info_col = QVBoxLayout()
        info_col.setSpacing(2)

        self.name_lbl = QLabel(self.name)
        self.name_lbl.setStyleSheet("color: white; font-size: 13px; font-weight: 600; background: transparent; border: none;")
        info_col.addWidget(self.name_lbl)

        detail_row = QHBoxLayout()
        detail_row.setSpacing(8)
        for val in [self.info["type"], self.info["port"], self.info["driver"]]:
            chip = QLabel(val)
            chip.setStyleSheet("""
                color: rgba(255,255,255,0.45);
                background: rgba(255,255,255,0.06);
                border-radius: 4px;
                border: none;
                font-size: 10px;
                padding: 1px 6px;
            """)
            detail_row.addWidget(chip)
        detail_row.addStretch()
        info_col.addLayout(detail_row)

        # Status + activity
        status_row = QHBoxLayout()
        status_row.setSpacing(8)
        self.status_lbl = QLabel("● Connected" if self._connected else "○ Disconnected")
        self.status_lbl.setStyleSheet(
            f"color: {'#00FF88' if self._connected else '#888888'}; font-size: 11px; background: transparent; border: none;"
        )
        status_row.addWidget(self.status_lbl)

        self.activity = ActivityBar("#00FF88" if self._connected else "#555")
        status_row.addWidget(self.activity)
        if self._connected:
            self.activity.start()

        status_row.addStretch()
        info_col.addLayout(status_row)

        layout.addLayout(info_col, 1)

        # Toggle button
        self.toggle_btn = QPushButton("Disconnect" if self._connected else "  Connect")
        self.toggle_btn.setFixedSize(110, 32)
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._apply_btn_style()
        self.toggle_btn.clicked.connect(self._toggle)
        layout.addWidget(self.toggle_btn)

    def _toggle(self):
        self._connected = not self._connected
        self._apply_style()
        self._apply_btn_style()
        self.icon_lbl.setStyleSheet(f"""
            background: {"rgba(0,120,212,0.18)" if self._connected else "rgba(255,255,255,0.06)"};
            border-radius: 10px; font-size: 22px; border: none;
        """)
        self.status_lbl.setText("● Connected" if self._connected else "○ Disconnected")
        self.status_lbl.setStyleSheet(
            f"color: {'#00FF88' if self._connected else '#888888'}; font-size: 11px; background: transparent; border: none;"
        )
        self.toggle_btn.setText("Disconnect" if self._connected else "  Connect")
        if self._connected:
            self.activity.color = QColor("#00FF88")
            self.activity.start()
        else:
            self.activity.stop()
        self._on_toggle(self.name, self._connected)

    def _apply_style(self):
        self.setStyleSheet(f"""
            DeviceCard {{
                background: {"rgba(0,120,212,0.10)" if self._connected else "rgba(255,255,255,0.04)"};
                border: 1px solid {"rgba(0,120,212,0.30)" if self._connected else "rgba(255,255,255,0.08)"};
                border-radius: 12px;
            }}
        """)

    def _apply_btn_style(self):
        if self._connected:
            bg, hover = "rgba(200,40,40,0.35)", "rgba(200,40,40,0.65)"
        else:
            bg, hover = "rgba(0,120,212,0.35)", "rgba(0,120,212,0.65)"
        self.toggle_btn.setStyleSheet(f"""
            QPushButton {{
                background: {bg};
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 12px;
                font-weight: 500;
            }}
            QPushButton:hover {{ background: {hover}; }}
        """)


class IODevicesApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state

        # Merge defaults into state.devices if keys missing
        for k, v in DEFAULT_CONNECTED.items():
            self.state.devices.setdefault(k, v)

        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Top header bar ─────────────────────────────────────────────────
        header = QWidget()
        header.setFixedHeight(56)
        header.setStyleSheet("background: rgba(0,0,0,0.18); border-bottom: 1px solid rgba(255,255,255,0.07);")
        hdr_lay = QHBoxLayout(header)
        hdr_lay.setContentsMargins(18, 0, 18, 0)

        title = QLabel("📱  I/O Device Manager")
        title.setStyleSheet("color: white; font-size: 16px; font-weight: 700;")
        hdr_lay.addWidget(title)
        hdr_lay.addStretch()

        self.summary_lbl = QLabel("")
        self.summary_lbl.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 12px;")
        hdr_lay.addWidget(self.summary_lbl)

        hdr_lay.addSpacing(12)

        refresh_btn = QPushButton("⟳  Refresh")
        refresh_btn.setFixedSize(90, 30)
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self._rebuild_tabs)
        refresh_btn.setStyleSheet("""
            QPushButton { background: rgba(255,255,255,0.08); color: white; border: none; border-radius: 7px; font-size: 12px; }
            QPushButton:hover { background: rgba(255,255,255,0.18); }
        """)
        hdr_lay.addWidget(refresh_btn)
        root.addWidget(header)

        # ── Tabs ───────────────────────────────────────────────────────────
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background: transparent;
            }
            QTabBar::tab {
                background: rgba(255,255,255,0.06);
                color: rgba(255,255,255,0.55);
                padding: 8px 22px;
                border-radius: 0px;
                font-size: 13px;
                min-width: 120px;
            }
            QTabBar::tab:selected {
                background: rgba(0,120,212,0.25);
                color: white;
                border-bottom: 2px solid #0078D4;
            }
            QTabBar::tab:hover { background: rgba(255,255,255,0.1); }
        """)
        root.addWidget(self.tabs, 1)

        # ── Status bar ─────────────────────────────────────────────────────
        self.status_bar = QLabel("")
        self.status_bar.setFixedHeight(22)
        self.status_bar.setStyleSheet(
            "color: rgba(255,255,255,0.35); font-size: 11px; padding: 0 18px; background: rgba(0,0,0,0.15);"
        )
        root.addWidget(self.status_bar)

        self._rebuild_tabs()

    def _rebuild_tabs(self):
        self.tabs.clear()

        # All tab
        self.tabs.addTab(self._make_device_list("all"),      "🔌  All Devices")
        self.tabs.addTab(self._make_device_list("input"),    "⌨️  Input")
        self.tabs.addTab(self._make_device_list("output"),   "🔊  Output")
        self.tabs.addTab(self._make_overview_tab(),          "📊  Overview")

        self._update_summary()

    def _make_device_list(self, category):
        widget = QWidget()
        widget.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(8)

        if category in ("all", "input"):
            if category == "all":
                lbl = QLabel("  ⌨️  Input Devices")
                lbl.setStyleSheet("color: rgba(255,255,255,0.45); font-size: 11px; letter-spacing: 1px; font-weight: 600;")
                layout.addWidget(lbl)
            for name, info in INPUT_DEVICES.items():
                connected = self.state.devices.get(name, False)
                card = DeviceCard(name, info, connected, self._on_toggle)
                layout.addWidget(card)

        if category == "all":
            spacer = QFrame()
            spacer.setFixedHeight(10)
            spacer.setStyleSheet("background: transparent; border: none;")
            layout.addWidget(spacer)
            lbl2 = QLabel("  🔊  Output Devices")
            lbl2.setStyleSheet("color: rgba(255,255,255,0.45); font-size: 11px; letter-spacing: 1px; font-weight: 600;")
            layout.addWidget(lbl2)

        if category in ("all", "output"):
            for name, info in OUTPUT_DEVICES.items():
                connected = self.state.devices.get(name, False)
                card = DeviceCard(name, info, connected, self._on_toggle)
                layout.addWidget(card)

        layout.addStretch()

        # Wrap in scroll area
        scroll = QScrollArea()
        scroll.setWidget(widget)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        return scroll

    def _make_overview_tab(self):
        widget = QWidget()
        widget.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)

        total_in  = len(INPUT_DEVICES)
        total_out = len(OUTPUT_DEVICES)
        conn_in   = sum(1 for n in INPUT_DEVICES  if self.state.devices.get(n, False))
        conn_out  = sum(1 for n in OUTPUT_DEVICES if self.state.devices.get(n, False))

        layout.addWidget(self._section_title("Device Overview"))

        grid = QGridLayout()
        grid.setSpacing(12)

        for i, (label, val, total, color) in enumerate([
            ("Input Devices",  conn_in,  total_in,  "#0078D4"),
            ("Output Devices", conn_out, total_out, "#00BCF2"),
        ]):
            card = QFrame()
            card.setStyleSheet(f"""
                QFrame {{
                    background: rgba(255,255,255,0.05);
                    border: 1px solid rgba(255,255,255,0.09);
                    border-radius: 12px;
                }}
            """)
            c_lay = QVBoxLayout(card)
            c_lay.setContentsMargins(16, 14, 16, 14)
            c_lay.setSpacing(8)

            t = QLabel(label)
            t.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 11px; letter-spacing: 1px; background: transparent; border: none;")
            c_lay.addWidget(t)

            v = QLabel(f"{val} / {total}")
            v.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: 300; background: transparent; border: none;")
            c_lay.addWidget(v)

            bar = QProgressBar()
            bar.setRange(0, total)
            bar.setValue(val)
            bar.setFixedHeight(6)
            bar.setTextVisible(False)
            bar.setStyleSheet(f"""
                QProgressBar {{ background: rgba(255,255,255,0.08); border-radius: 3px; border: none; }}
                QProgressBar::chunk {{ background: {color}; border-radius: 3px; }}
            """)
            c_lay.addWidget(bar)

            sub = QLabel("Connected")
            sub.setStyleSheet("color: rgba(255,255,255,0.35); font-size: 11px; background: transparent; border: none;")
            c_lay.addWidget(sub)

            grid.addWidget(card, 0, i)

        layout.addLayout(grid)

        # Per-device status list
        layout.addWidget(self._section_title("Device Status"))

        all_devices = {**INPUT_DEVICES, **OUTPUT_DEVICES}
        status_grid = QGridLayout()
        status_grid.setSpacing(8)
        for i, (name, info) in enumerate(all_devices.items()):
            connected = self.state.devices.get(name, False)
            pill = QLabel(f"{info['icon']} {name}")
            pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pill.setFixedHeight(34)
            pill.setStyleSheet(f"""
                QLabel {{
                    background: {"rgba(0,120,212,0.2)" if connected else "rgba(255,255,255,0.04)"};
                    color: {"white" if connected else "rgba(255,255,255,0.35)"};
                    border: 1px solid {"rgba(0,120,212,0.35)" if connected else "rgba(255,255,255,0.07)"};
                    border-radius: 8px;
                    font-size: 12px;
                }}
            """)
            status_grid.addWidget(pill, i // 3, i % 3)

        layout.addLayout(status_grid)
        layout.addStretch()
        return widget

    def _on_toggle(self, name, connected):
        self.state.devices[name] = connected
        icon = {**INPUT_DEVICES, **OUTPUT_DEVICES}.get(name, {}).get("icon", "📦")
        self.state.add_notification(
            f"{name}: {'Connected' if connected else 'Disconnected'}", icon
        )
        self._update_summary()

    def _update_summary(self):
        total = len(self.state.devices)
        connected = sum(1 for v in self.state.devices.values() if v)
        self.summary_lbl.setText(f"{connected}/{total} devices connected")
        self.status_bar.setText(
            f"  Input: {sum(1 for n in INPUT_DEVICES if self.state.devices.get(n,False))}/{len(INPUT_DEVICES)} connected  │  "
            f"Output: {sum(1 for n in OUTPUT_DEVICES if self.state.devices.get(n,False))}/{len(OUTPUT_DEVICES)} connected"
        )

    def _section_title(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet("color: white; font-size: 14px; font-weight: 600; margin-top: 4px;")
        return lbl
