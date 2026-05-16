"""
SmartOS - Task Manager Application
Shows running processes, CPU/RAM usage, and allows ending tasks.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTableWidget, QTableWidgetItem,
                              QHeaderView, QProgressBar, QFrame, QTabWidget)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QFont
import random


class TaskManagerApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self._setup_ui()
        self._start_refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Tabs
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid rgba(255,255,255,0.1); border-radius: 8px; }
            QTabBar::tab {
                background: rgba(255,255,255,0.06);
                color: rgba(255,255,255,0.6);
                padding: 6px 18px;
                border-radius: 6px;
                margin-right: 2px;
                font-size: 12px;
            }
            QTabBar::tab:selected { background: #0078D4; color: white; }
        """)

        # Processes tab
        proc_widget = QWidget()
        proc_lay = QVBoxLayout(proc_widget)
        proc_lay.setContentsMargins(8, 8, 8, 8)
        proc_lay.setSpacing(8)

        self.proc_table = QTableWidget(0, 4)
        self.proc_table.setHorizontalHeaderLabels(["PID", "Name", "Memory (MB)", "CPU %"])
        self.proc_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.proc_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.proc_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.proc_table.setStyleSheet("""
            QTableWidget {
                background: transparent;
                color: white;
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 8px;
                gridline-color: rgba(255,255,255,0.06);
                font-size: 12px;
            }
            QTableWidget::item { padding: 5px 8px; }
            QTableWidget::item:selected { background: rgba(0,120,212,0.4); }
            QHeaderView::section {
                background: rgba(255,255,255,0.08);
                color: rgba(255,255,255,0.6);
                padding: 6px;
                border: none;
                font-size: 11px;
                font-weight: 600;
                letter-spacing: 0.5px;
            }
        """)
        proc_lay.addWidget(self.proc_table, 1)

        end_btn = QPushButton("🛑  End Task")
        end_btn.setFixedHeight(34)
        end_btn.setStyleSheet("""
            QPushButton {
                background: rgba(200,0,0,0.4);
                color: white;
                border: 1px solid rgba(200,0,0,0.5);
                border-radius: 7px;
                font-size: 13px;
                padding: 0 16px;
            }
            QPushButton:hover { background: rgba(200,0,0,0.7); }
        """)
        end_btn.clicked.connect(self._end_task)
        proc_lay.addWidget(end_btn, 0, Qt.AlignmentFlag.AlignRight)

        tabs.addTab(proc_widget, "⚙️ Processes")

        # Performance tab
        perf_widget = QWidget()
        perf_lay = QVBoxLayout(perf_widget)
        perf_lay.setContentsMargins(12, 12, 12, 12)
        perf_lay.setSpacing(14)

        # CPU
        cpu_title = QLabel("CPU Usage")
        cpu_title.setStyleSheet("color: rgba(255,255,255,0.6); font-size: 11px; letter-spacing: 1px; font-weight: 600;")
        perf_lay.addWidget(cpu_title)
        self.cpu_bar = self._make_progress_bar("#0078D4")
        perf_lay.addWidget(self.cpu_bar)
        self.cpu_label = QLabel("0%")
        self.cpu_label.setStyleSheet("color: white; font-size: 22px; font-weight: 300;")
        perf_lay.addWidget(self.cpu_label)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: rgba(255,255,255,0.08); border: none; max-height: 1px;")
        perf_lay.addWidget(sep)

        # RAM
        ram_title = QLabel("Memory (RAM)")
        ram_title.setStyleSheet(cpu_title.styleSheet())
        perf_lay.addWidget(ram_title)
        self.ram_bar = self._make_progress_bar("#00BCF2")
        perf_lay.addWidget(self.ram_bar)
        self.ram_label = QLabel("")
        self.ram_label.setStyleSheet("color: white; font-size: 15px; font-weight: 300;")
        perf_lay.addWidget(self.ram_label)

        perf_lay.addStretch()
        tabs.addTab(perf_widget, "📊 Performance")

        layout.addWidget(tabs)

    def _make_progress_bar(self, color):
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setFixedHeight(12)
        bar.setTextVisible(False)
        bar.setStyleSheet(f"""
            QProgressBar {{ background: rgba(255,255,255,0.08); border-radius: 6px; border: none; }}
            QProgressBar::chunk {{ background: {color}; border-radius: 6px; }}
        """)
        return bar

    def _start_refresh(self):
        self._refresh()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh)
        self.timer.start(1500)

    def _refresh(self):
        # Update process table
        procs = self.state.processes
        self.proc_table.setRowCount(len(procs))
        for i, p in enumerate(procs):
            cpu_val = random.randint(0, 15)
            p["cpu"] = cpu_val
            for j, val in enumerate([str(p["pid"]), p["name"], str(p["memory"]), f"{cpu_val}%"]):
                item = QTableWidgetItem(val)
                item.setForeground(QColor("white"))
                self.proc_table.setItem(i, j, item)

        # Performance
        total_cpu = sum(p["cpu"] for p in procs)
        cpu_pct = min(total_cpu, 100)
        self.cpu_bar.setValue(cpu_pct)
        self.cpu_label.setText(f"{cpu_pct}%")

        used_pct = int(self.state.used_ram / self.state.total_ram * 100)
        self.ram_bar.setValue(used_pct)
        self.ram_label.setText(
            f"{self.state.used_ram} MB / {self.state.total_ram} MB  ({used_pct}%)"
        )

    def _end_task(self):
        row = self.proc_table.currentRow()
        if row < 0:
            return
        pid_item = self.proc_table.item(row, 0)
        if pid_item:
            pid = int(pid_item.text())
            self.state.remove_process(pid)
            self._refresh()
