"""
SmartOS - WiFi Manager Application
Simulated WiFi networks with connect/disconnect.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QScrollArea)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor
import random

FAKE_NETWORKS = [
    {"ssid": "SmartOS-Network", "strength": 95, "secured": False},
    {"ssid": "HomeWifi_5G",     "strength": 78, "secured": True},
    {"ssid": "Office_Network",  "strength": 62, "secured": True},
    {"ssid": "Guest_Wifi",      "strength": 55, "secured": False},
    {"ssid": "AndroidHotspot",  "strength": 40, "secured": True},
    {"ssid": "Neighbor_Net",    "strength": 25, "secured": True},
]


def _signal_icon(strength):
    if strength >= 80:  return "▂▄▆█"
    if strength >= 60:  return "▂▄▆░"
    if strength >= 40:  return "▂▄░░"
    return "▂░░░"


class WiFiApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self._scanning = False
        self._setup_ui()
        self._refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("📶  WiFi Manager")
        title.setStyleSheet("color: white; font-size: 16px; font-weight: 600;")
        hdr.addWidget(title)
        hdr.addStretch()

        self.scan_btn = QPushButton("⟳  Scan")
        self.scan_btn.setFixedHeight(30)
        self.scan_btn.clicked.connect(self._scan)
        self.scan_btn.setStyleSheet("""
            QPushButton { background: rgba(0,120,212,0.35); color: white; border: none; border-radius: 6px; font-size: 12px; padding: 0 12px; }
            QPushButton:hover { background: rgba(0,120,212,0.6); }
        """)
        hdr.addWidget(self.scan_btn)
        layout.addLayout(hdr)

        # Current connection status
        self.status_card = QFrame()
        self.status_card.setStyleSheet("background: rgba(0,120,212,0.15); border: 1px solid rgba(0,120,212,0.3); border-radius: 10px;")
        sc_lay = QHBoxLayout(self.status_card)
        sc_lay.setContentsMargins(14, 10, 14, 10)
        self.status_icon = QLabel("📶")
        self.status_icon.setStyleSheet("font-size: 22px; background: transparent; border: none;")
        sc_lay.addWidget(self.status_icon)
        status_info = QVBoxLayout()
        status_info.setSpacing(2)
        self.status_title = QLabel("Connected")
        self.status_title.setStyleSheet("color: #00FF88; font-size: 13px; font-weight: 600; background: transparent; border: none;")
        status_info.addWidget(self.status_title)
        self.status_net = QLabel(self.state.wifi_name)
        self.status_net.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 12px; background: transparent; border: none;")
        status_info.addWidget(self.status_net)
        sc_lay.addLayout(status_info)
        sc_lay.addStretch()
        self.disconnect_btn = QPushButton("Disconnect")
        self.disconnect_btn.setFixedSize(100, 28)
        self.disconnect_btn.setStyleSheet("""
            QPushButton { background: rgba(200,0,0,0.3); color: white; border: none; border-radius: 6px; font-size: 12px; }
            QPushButton:hover { background: rgba(200,0,0,0.6); }
        """)
        self.disconnect_btn.clicked.connect(self._disconnect)
        sc_lay.addWidget(self.disconnect_btn)
        layout.addWidget(self.status_card)

        # Network list label
        net_lbl = QLabel("Available Networks")
        net_lbl.setStyleSheet("color: rgba(255,255,255,0.45); font-size: 11px; letter-spacing: 0.5px; font-weight: 600;")
        layout.addWidget(net_lbl)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent; border: none;")
        self.net_container = QWidget()
        self.net_container.setStyleSheet("background: transparent;")
        self.net_layout = QVBoxLayout(self.net_container)
        self.net_layout.setContentsMargins(0, 0, 0, 0)
        self.net_layout.setSpacing(6)
        scroll.setWidget(self.net_container)
        layout.addWidget(scroll, 1)

    def _refresh(self):
        while self.net_layout.count():
            item = self.net_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for net in FAKE_NETWORKS:
            strength = net["strength"] + random.randint(-5, 5)
            card = self._make_net_card(net["ssid"], strength, net["secured"])
            self.net_layout.addWidget(card)
        self.net_layout.addStretch()

        # Update status card
        if self.state.wifi_connected:
            self.status_title.setText("Connected")
            self.status_title.setStyleSheet("color: #00FF88; font-size: 13px; font-weight: 600; background: transparent; border: none;")
            self.status_net.setText(self.state.wifi_name)
            self.disconnect_btn.setEnabled(True)
        else:
            self.status_title.setText("Not Connected")
            self.status_title.setStyleSheet("color: #FF4444; font-size: 13px; font-weight: 600; background: transparent; border: none;")
            self.status_net.setText("")
            self.disconnect_btn.setEnabled(False)

    def _make_net_card(self, ssid, strength, secured):
        card = QFrame()
        is_connected = self.state.wifi_connected and ssid == self.state.wifi_name
        card.setStyleSheet(f"""
            QFrame {{
                background: {"rgba(0,120,212,0.12)" if is_connected else "rgba(255,255,255,0.04)"};
                border: 1px solid {"rgba(0,120,212,0.35)" if is_connected else "rgba(255,255,255,0.07)"};
                border-radius: 9px;
            }}
        """)
        row = QHBoxLayout(card)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(10)

        sig_lbl = QLabel(_signal_icon(strength))
        sig_lbl.setStyleSheet("color: #00BCF2; font-size: 11px; background: transparent; border: none; font-family: monospace;")
        row.addWidget(sig_lbl)

        name_lbl = QLabel(f"{'🔒 ' if secured else ''}{ssid}")
        name_lbl.setStyleSheet("color: white; font-size: 13px; background: transparent; border: none;")
        row.addWidget(name_lbl, 1)

        pct_lbl = QLabel(f"{strength}%")
        pct_lbl.setStyleSheet("color: rgba(255,255,255,0.4); font-size: 11px; background: transparent; border: none;")
        row.addWidget(pct_lbl)

        if is_connected:
            conn_lbl = QLabel("✓ Connected")
            conn_lbl.setStyleSheet("color: #00FF88; font-size: 11px; background: transparent; border: none;")
            row.addWidget(conn_lbl)
        else:
            conn_btn = QPushButton("Connect")
            conn_btn.setFixedSize(78, 26)
            conn_btn.setStyleSheet("""
                QPushButton { background: rgba(0,120,212,0.3); color: white; border: none; border-radius: 5px; font-size: 11px; }
                QPushButton:hover { background: rgba(0,120,212,0.6); }
            """)
            conn_btn.clicked.connect(lambda c=False, s=ssid: self._connect(s))
            row.addWidget(conn_btn)

        return card

    def _connect(self, ssid):
        self.state.wifi_connected = True
        self.state.wifi_name = ssid
        self.state.add_notification(f"Connected to {ssid}", "📶")
        self._refresh()

    def _disconnect(self):
        self.state.wifi_connected = False
        self.state.add_notification("WiFi disconnected", "📶")
        self._refresh()

    def _scan(self):
        self.scan_btn.setText("Scanning...")
        self.scan_btn.setEnabled(False)
        QTimer.singleShot(1500, self._finish_scan)

    def _finish_scan(self):
        self.scan_btn.setText("⟳  Scan")
        self.scan_btn.setEnabled(True)
        self._refresh()
