"""
SmartOS - State Manager
Holds global application state shared between all modules.
"""

import json
import os


class StateManager:
    def __init__(self):
        self.current_user = None
        self.theme = "dark"
        self.accent_color = "#0078D4"
        self.wallpaper = "gradient_blue"
        self.volume = 70
        self.language = "en"

        # Simulated memory
        self.total_ram = 8192  # MB
        self.used_ram = 1024

        # Running processes
        self.processes = []
        self.next_pid = 1000

        # File system root
        self.fs = {}
        self._init_filesystem()

        # Users
        self.users = {
            "admin":   {"password": "admin123",   "role": "admin",   "display": "Administrator"},
            "student": {"password": "student123", "role": "user",    "display": "Student"},
            "guest":   {"password": "guest",      "role": "guest",   "display": "Guest"},
        }

        # Desktop items
        self.desktop_items = []
        self._init_desktop_items()

        # Recycle bin
        self.recycle_bin = []

        # Clipboard
        self.clipboard = None
        self.clipboard_op = None  # 'copy' or 'cut'

        # Open windows registry (name -> widget)
        self.open_windows = {}

        # Notifications
        self.notifications = []

        # WiFi
        self.wifi_connected = True
        self.wifi_name = "SmartOS-Network"

        # Devices
        self.devices = {
            "Keyboard": True,
            "Mouse": True,
            "Printer": False,
            "USB Drive": True,
            "Speaker": True,
            "Webcam": False,
        }

        # Wallpaper options
        self.wallpaper_options = [
            "gradient_blue",
            "gradient_purple",
            "gradient_green",
            "gradient_dark",
            "gradient_sunset",
        ]

    def _init_filesystem(self):
        self.fs = {
            "Documents": {"type": "folder", "children": {
                "Welcome.txt": {"type": "file", "content": "Welcome to SmartOS!\nThis is your Documents folder."},
                "Notes.txt":   {"type": "file", "content": "SmartOS Notes\n==============\n"},
            }},
            "Downloads": {"type": "folder", "children": {}},
            "Pictures":  {"type": "folder", "children": {
                "Wallpaper1.png": {"type": "file", "content": "[image data]"},
            }},
            "Music":     {"type": "folder", "children": {}},
            "Videos":    {"type": "folder", "children": {}},
            "Trash":     {"type": "folder", "children": {}},
        }

    def _init_desktop_items(self):
        self.desktop_items = [
            {"name": "This PC",      "icon": "💻", "type": "system", "action": "file_manager"},
            {"name": "Documents",    "icon": "📁", "type": "folder", "action": "folder:Documents"},
            {"name": "Terminal",     "icon": "🖥️", "type": "app",    "action": "terminal"},
            {"name": "Text Editor",  "icon": "📝", "type": "app",    "action": "text_editor"},
            {"name": "Calculator",   "icon": "🧮", "type": "app",    "action": "calculator"},
            {"name": "Settings",     "icon": "⚙️", "type": "app",    "action": "settings"},
            {"name": "Recycle Bin",  "icon": "🗑️", "type": "system", "action": "recycle_bin"},
            {"name": "I/O Devices", "icon": "📱", "type": "app",    "action": "io_devices"},
        ]

    def add_process(self, name, memory_mb):
        pid = self.next_pid
        self.next_pid += 1
        proc = {"pid": pid, "name": name, "memory": memory_mb, "cpu": 0}
        self.processes.append(proc)
        self.used_ram = min(self.total_ram, self.used_ram + memory_mb)
        return pid

    def remove_process(self, pid):
        for p in self.processes:
            if p["pid"] == pid:
                self.used_ram = max(0, self.used_ram - p["memory"])
                self.processes.remove(p)
                return

    def authenticate(self, username, password):
        user = self.users.get(username)
        if user and user["password"] == password:
            self.current_user = username
            return True
        return False

    def get_display_name(self):
        if self.current_user:
            return self.users[self.current_user]["display"]
        return "User"

    def get_role(self):
        if self.current_user:
            return self.users[self.current_user]["role"]
        return "guest"

    def add_notification(self, message, icon="ℹ️"):
        self.notifications.append({"msg": message, "icon": icon})
        if len(self.notifications) > 20:
            self.notifications.pop(0)

    def delete_to_recycle(self, name, content):
        self.recycle_bin.append({"name": name, "content": content})

    def restore_from_recycle(self, index):
        if 0 <= index < len(self.recycle_bin):
            item = self.recycle_bin.pop(index)
            return item
        return None

    def empty_recycle_bin(self):
        self.recycle_bin.clear()
