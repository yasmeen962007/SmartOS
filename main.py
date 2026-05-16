"""
SmartOS - Customized Operating System Simulator
Main Entry Point
"""

import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from boot_screen import BootScreen
from state_manager import StateManager


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("SmartOS")
    app.setApplicationVersion("1.0.0")

    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # High DPI support
    # app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

    # Initialize global state
    state = StateManager()

    # Start with boot screen
    boot = BootScreen(state)
    boot.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
