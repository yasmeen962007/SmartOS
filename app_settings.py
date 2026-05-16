"""
SmartOS - Settings Application
Full settings panel: theme, wallpaper, accent color, volume, user settings.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QSlider, QComboBox,
                              QListWidget, QListWidgetItem, QStackedWidget,
                              QLineEdit, QInputDialog, QMessageBox, QGridLayout,
                              QSpinBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont


ACCENT_COLORS = {
    "Blue":   "#0078D4",
    "Cyan":   "#00BCF2",
    "Green":  "#107C10",
    "Purple": "#8A2BE2",
    "Orange": "#D83B01",
    "Pink":   "#E74856",
    "Gold":   "#FFB900",
}

WALLPAPERS = {
    "gradient_blue":   "🌊 Ocean Blue",
    "gradient_purple": "🌌 Deep Space",
    "gradient_green":  "🌲 Forest",
    "gradient_dark":   "⚫ Midnight",
    "gradient_sunset": "🌅 Sunset",
}


class SettingsApp(QWidget):
    def __init__(self, state, desktop):
        super().__init__()
        self.state = state
        self.desktop = desktop
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        sidebar = QWidget()
        sidebar.setFixedWidth(180)
        sidebar.setStyleSheet("background: rgba(0,0,0,0.2); border-right: 1px solid rgba(255,255,255,0.08);")
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(10, 16, 10, 16)
        side_layout.setSpacing(2)

        side_title = QLabel("⚙️  Settings")
        side_title.setStyleSheet("color: white; font-size: 14px; font-weight: 600; padding: 0 6px 12px 6px;")
        side_layout.addWidget(side_title)

        self.pages_list = QListWidget()
        self.pages_list.setStyleSheet("""
            QListWidget { background: transparent; border: none; color: rgba(255,255,255,0.75); font-size: 13px; }
            QListWidget::item { padding: 8px 10px; border-radius: 7px; }
            QListWidget::item:selected { background: rgba(0,120,212,0.4); color: white; }
            QListWidget::item:hover { background: rgba(255,255,255,0.07); }
        """)
        pages = ["🎨  Appearance", "🖼️  Wallpaper", "🔊  Sound", "👤  Account", "🔐  Security", "🌐  Language", "ℹ️  About"]
        for p in pages:
            self.pages_list.addItem(p)
        self.pages_list.setCurrentRow(0)
        self.pages_list.currentRowChanged.connect(self._switch_page)
        side_layout.addWidget(self.pages_list, 1)

        layout.addWidget(sidebar)

        # Pages
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: transparent;")
        self.stack.addWidget(self._make_appearance_page())
        self.stack.addWidget(self._make_wallpaper_page())
        self.stack.addWidget(self._make_sound_page())
        self.stack.addWidget(self._make_account_page())
        self.stack.addWidget(self._make_security_page())
        self.stack.addWidget(self._make_language_page())
        self.stack.addWidget(self._make_about_page())
        layout.addWidget(self.stack, 1)

    def _switch_page(self, idx):
        self.stack.setCurrentIndex(idx)

    def _make_appearance_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(16)
        lay.addWidget(self._section_title("🎨 Appearance"))

        # Theme
        lay.addWidget(self._label("Color Theme"))
        theme_row = QHBoxLayout()
        for theme, label in [("dark", "🌙 Dark"), ("light", "☀️ Light")]:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setChecked(self.state.theme == theme)
            btn.setFixedHeight(40)
            btn.setStyleSheet(self._toggle_btn_style())
            btn.clicked.connect(lambda c, t=theme: self._set_theme(t))
            theme_row.addWidget(btn)
        lay.addLayout(theme_row)

        lay.addWidget(self._label("Accent Color"))
        color_grid = QGridLayout()
        color_grid.setSpacing(8)
        for i, (name, color) in enumerate(ACCENT_COLORS.items()):
            btn = QPushButton(name)
            btn.setFixedSize(80, 32)
            selected = "3px solid white" if self.state.accent_color == color else "none"
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {color};
                    color: white;
                    border: {selected};
                    border-radius: 7px;
                    font-size: 11px;
                    font-weight: 500;
                }}
                QPushButton:hover {{ opacity: 0.85; }}
            """)
            btn.clicked.connect(lambda c=False, col=color: self._set_accent(col))
            color_grid.addWidget(btn, i // 4, i % 4)
        lay.addLayout(color_grid)
        lay.addStretch()
        return w

    def _make_wallpaper_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)
        lay.addWidget(self._section_title("🖼️ Wallpaper"))
        lay.addWidget(self._label("Choose Background"))

        for key, label in WALLPAPERS.items():
            row = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setStyleSheet("color: white; font-size: 13px;")
            row.addWidget(lbl)
            row.addStretch()
            btn = QPushButton("Apply" if self.state.wallpaper != key else "✓ Active")
            btn.setFixedSize(80, 28)
            is_active = self.state.wallpaper == key
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {"#0078D4" if is_active else "rgba(255,255,255,0.1)"};
                    color: white;
                    border: none;
                    border-radius: 6px;
                    font-size: 12px;
                }}
                QPushButton:hover {{ background: #0078D4; }}
            """)
            btn.clicked.connect(lambda c=False, k=key: self._set_wallpaper(k))
            row.addWidget(btn)
            lay.addLayout(row)
        lay.addStretch()
        return w

    def _make_sound_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)
        lay.addWidget(self._section_title("🔊 Sound"))
        lay.addWidget(self._label(f"System Volume: {self.state.volume}%"))

        self.vol_label = lay.itemAt(lay.count() - 1).widget()

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 100)
        slider.setValue(self.state.volume)
        slider.setStyleSheet("""
            QSlider::groove:horizontal { background: rgba(255,255,255,0.1); height: 6px; border-radius: 3px; }
            QSlider::handle:horizontal { background: #0078D4; width: 18px; height: 18px; border-radius: 9px; margin: -6px 0; }
            QSlider::sub-page:horizontal { background: #0078D4; border-radius: 3px; }
        """)
        slider.valueChanged.connect(lambda v: (setattr(self.state, 'volume', v),
                                               self.vol_label.setText(f"System Volume: {v}%")))
        lay.addWidget(slider)
        lay.addStretch()
        return w

    def _make_account_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)
        lay.addWidget(self._section_title("👤 Account"))

        display = self.state.get_display_name()
        role = self.state.get_role()
        username = self.state.current_user

        avatar = QLabel("👤")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setStyleSheet("font-size: 52px;")
        lay.addWidget(avatar)

        for label, value in [("Display Name:", display), ("Username:", username), ("Role:", role.capitalize())]:
            row = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 12px; min-width: 120px;")
            val = QLabel(value)
            val.setStyleSheet("color: white; font-size: 13px;")
            row.addWidget(lbl)
            row.addWidget(val)
            row.addStretch()
            lay.addLayout(row)

        lay.addStretch()
        return w

    def _make_security_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)
        lay.addWidget(self._section_title("🔐 Security"))

        change_btn = QPushButton("🔑  Change Password")
        change_btn.setFixedHeight(40)
        change_btn.setStyleSheet("""
            QPushButton {
                background: rgba(255,255,255,0.08);
                color: white;
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                font-size: 13px;
            }
            QPushButton:hover { background: rgba(0,120,212,0.3); }
        """)
        change_btn.clicked.connect(self._change_password)
        lay.addWidget(change_btn)

        lock_btn = QPushButton("🔒  Lock Screen")
        lock_btn.setFixedHeight(40)
        lock_btn.setStyleSheet(change_btn.styleSheet())
        lock_btn.clicked.connect(self._lock_screen)
        lay.addWidget(lock_btn)

        logout_btn = QPushButton("🚪  Logout")
        logout_btn.setFixedHeight(40)
        logout_btn.setStyleSheet("""
            QPushButton {
                background: rgba(200,0,0,0.2);
                color: white;
                border: 1px solid rgba(200,0,0,0.3);
                border-radius: 8px;
                font-size: 13px;
            }
            QPushButton:hover { background: rgba(200,0,0,0.5); }
        """)
        logout_btn.clicked.connect(self._logout)
        lay.addWidget(logout_btn)
        lay.addStretch()
        return w

    def _make_language_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(12)
        lay.addWidget(self._section_title("🌐 Language"))

        lay.addWidget(self._label("System Language"))
        combo = QComboBox()
        combo.addItems(["English", "العربية (Arabic)"])
        combo.setCurrentIndex(0 if self.state.language == "en" else 1)
        combo.setStyleSheet("""
            QComboBox {
                background: rgba(255,255,255,0.08);
                color: white;
                border: 1px solid rgba(255,255,255,0.12);
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
            }
            QComboBox QAbstractItemView { background: #1a2744; color: white; selection-background-color: #0078D4; }
        """)
        combo.currentIndexChanged.connect(lambda i: setattr(self.state, 'language', 'en' if i == 0 else 'ar'))
        lay.addWidget(combo)
        lay.addStretch()
        return w

    def _make_about_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(8)
        lay.addWidget(self._section_title("ℹ️ About SmartOS"))

        logo = QLabel("SmartOS")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet("font-size: 32px; font-weight: 300; color: white; letter-spacing: 4px; margin: 10px 0;")
        lay.addWidget(logo)

        for label, value in [
            ("Version", "1.0.0"),
            ("Build", "University Edition"),
            ("Framework", "Python + PyQt6"),
            ("Architecture", "x86_64"),
            ("Kernel", "SmartOS 1.0"),
        ]:
            row = QHBoxLayout()
            l = QLabel(f"{label}:")
            l.setStyleSheet("color: rgba(255,255,255,0.5); font-size: 12px; min-width: 100px;")
            v = QLabel(value)
            v.setStyleSheet("color: white; font-size: 13px;")
            row.addWidget(l); row.addWidget(v); row.addStretch()
            lay.addLayout(row)

        lay.addStretch()
        return w

    def _set_theme(self, theme):
        self.state.theme = theme

    def _set_accent(self, color):
        self.state.accent_color = color

    def _set_wallpaper(self, key):
        self.state.wallpaper = key
        self.desktop.update()
        # Refresh wallpaper page
        self.stack.removeWidget(self.stack.widget(1))
        self.stack.insertWidget(1, self._make_wallpaper_page())
        self.stack.setCurrentIndex(1)

    def _change_password(self):
        old, ok = QInputDialog.getText(self, "Change Password", "Current password:", QLineEdit.EchoMode.Password)
        if not ok: return
        user = self.state.users.get(self.state.current_user, {})
        if user.get("password") != old:
            QMessageBox.warning(self, "Error", "Incorrect current password.")
            return
        new, ok2 = QInputDialog.getText(self, "Change Password", "New password:", QLineEdit.EchoMode.Password)
        if ok2 and new.strip():
            user["password"] = new.strip()
            QMessageBox.information(self, "Success", "Password changed successfully.")

    def _lock_screen(self):
        from lock_screen import LockScreen
        lock = LockScreen(self.state)
        # Replace desktop with lock screen
        desktop = self.window().parent() if self.window().parent() else self.window()
        lock.show()

    def _logout(self):
        reply = QMessageBox.question(self, "Logout", "Are you sure you want to logout?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.state.current_user = None
            # Find desktop and close it
            from PyQt6.QtWidgets import QApplication
            from login_screen import LoginScreen
            for w in QApplication.instance().topLevelWidgets():
                w.close()
            login = LoginScreen(self.state)
            login.show()

    def _section_title(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet("color: white; font-size: 16px; font-weight: 600; margin-bottom: 4px;")
        return lbl

    def _label(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet("color: rgba(255,255,255,0.55); font-size: 11px; letter-spacing: 0.5px;")
        return lbl

    def _toggle_btn_style(self):
        return """
            QPushButton {
                background: rgba(255,255,255,0.08);
                color: rgba(255,255,255,0.75);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                font-size: 13px;
            }
            QPushButton:checked { background: #0078D4; color: white; border-color: transparent; }
            QPushButton:hover { background: rgba(0,120,212,0.3); }
        """
