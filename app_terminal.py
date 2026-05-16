"""
SmartOS - Terminal Application
Built-in command-line terminal with OS commands.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QTextEdit, QLineEdit, QScrollBar)
from PyQt6.QtCore import Qt, QDate, QTime
from PyQt6.QtGui import QFont, QTextCursor, QColor

import os


class TerminalApp(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self.cwd = "/"
        self.history = []
        self.history_idx = -1
        self._setup_ui()
        self._print_welcome()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Output area
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Courier New", 11))
        self.output.setStyleSheet("""
            QTextEdit {
                background: #0C0C0C;
                color: #CCCCCC;
                border: none;
                padding: 10px;
            }
            QScrollBar:vertical {
                background: #1a1a1a;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #444;
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.output, 1)

        # Input row
        input_row = QWidget()
        input_row.setStyleSheet("background: #1a1a1a;")
        input_layout = QHBoxLayout(input_row)
        input_layout.setContentsMargins(10, 6, 10, 6)
        input_layout.setSpacing(6)

        self.prompt_label = QLabel(f"smartos@{self.state.current_user or 'user'}:~$")
        self.prompt_label.setFont(QFont("Courier New", 11))
        self.prompt_label.setStyleSheet("color: #00FF88; background: transparent;")
        input_layout.addWidget(self.prompt_label)

        self.cmd_input = QLineEdit()
        self.cmd_input.setFont(QFont("Courier New", 11))
        self.cmd_input.setStyleSheet("""
            QLineEdit {
                background: transparent;
                color: #CCCCCC;
                border: none;
                caret-color: #00FF88;
            }
        """)
        self.cmd_input.returnPressed.connect(self._execute_command)
        self.cmd_input.installEventFilter(self)
        input_layout.addWidget(self.cmd_input, 1)

        layout.addWidget(input_row)

    def _print_welcome(self):
        self._print("╔══════════════════════════════════════════╗", "#00FF88")
        self._print("║         SmartOS Terminal v1.0            ║", "#00FF88")
        self._print("╚══════════════════════════════════════════╝", "#00FF88")
        self._print(f"Logged in as: {self.state.current_user}", "#888888")
        self._print("Type 'help' for a list of commands.\n", "#888888")

    def _print(self, text, color="#CCCCCC"):
        cursor = self.output.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.output.setTextCursor(cursor)
        self.output.setTextColor(QColor(color))
        self.output.insertPlainText(text + "\n")
        self.output.ensureCursorVisible()

    def _execute_command(self):
        cmd = self.cmd_input.text().strip()
        if not cmd:
            return
        self.history.insert(0, cmd)
        self.history_idx = -1

        self._print(f"smartos@{self.state.current_user or 'user'}:~$ {cmd}", "#00BFFF")
        self.cmd_input.clear()

        parts = cmd.split()
        command = parts[0].lower()
        args = parts[1:]

        handlers = {
            "help": self._cmd_help,
            "clear": self._cmd_clear,
            "cls": self._cmd_clear,
            "ls": lambda a: self._cmd_ls(a),
            "dir": lambda a: self._cmd_ls(a),
            "ls-a": lambda a: self._cmd_ls(["-a"] + a),
            "ls-l": lambda a: self._cmd_ls(["-l"] + a),
            "cd": lambda a: self._cmd_cd(a),
            "mkdir": lambda a: self._cmd_mkdir(a),
            "touch": lambda a: self._cmd_touch(a),
            "del": lambda a: self._cmd_del(a),
            "rm": lambda a: self._cmd_del(a),
            "rm-i": lambda a: self._cmd_del(["-i"] + a),
            "rm-v": lambda a: self._cmd_del(["-v"] + a),
            "rm-iv": lambda a: self._cmd_del(["-i", "-v"] + a),
            "rm-d": lambda a: self._cmd_del(["-d"] + a),
            "rename": lambda a: self._cmd_rename(a),
            "date": self._cmd_date,
            "time": self._cmd_time,
            "whoami": self._cmd_whoami,
            "systeminfo": self._cmd_sysinfo,
            "echo": lambda a: self._cmd_echo(a),
            "shutdown": self._cmd_shutdown,
            "restart": self._cmd_restart,
            "pwd": self._cmd_pwd,
            "cat": lambda a: self._cmd_cat(a),
            "cat-n": lambda a: self._cmd_cat(["-n"] + a),
            "cat-s": lambda a: self._cmd_cat(["-s"] + a),
            "cat-b": lambda a: self._cmd_cat(["-b"] + a),
            "ps": self._cmd_ps,
            "kill": lambda a: self._cmd_kill(a),
            "free": self._cmd_free,
            "uname": self._cmd_uname,
            "state": self._cmd_state,
            "nano": lambda a: self._cmd_nano(a),
            "bash": self._cmd_bash,
            "chmod": lambda a: self._cmd_chmod(a),
        }

        handler = handlers.get(command)
        if handler:
            try:
                if command in ("ls", "dir", "ls-a", "ls-l", "cd", "mkdir", "touch", "del", "rm", "rm-i", "rm-v", "rm-iv", "rm-d", "rename", "echo", "cat", "cat-n", "cat-s", "cat-b", "kill", "nano", "chmod"):
                    handler(args)
                else:
                    handler()
            except Exception as e:
                self._print(f"Error: {e}", "#FF4444")
        else:
            self._print(f"'{command}': command not found. Type 'help' for help.", "#FF6666")

    def _cmd_help(self):
        cmds = [
            ("🟢 1) أوامر أساسية (Basic Commands)", ""),
            ("help", "Show this help"),
            ("clear/cls", "Clear terminal"),
            ("ls", "List directory contents"),
            ("ls-a", "List all files (including hidden)"),
            ("ls-l", "List in detailed format"),
            ("pwd", "Print working directory"),
            ("cd <dir>", "Change directory"),
            ("🟡 2) أوامر الملفات (File System)", ""),
            ("mkdir <name>", "Create directory"),
            ("touch <file>", "Create empty file"),
            ("rm <file>", "Delete file"),
            ("rm-i <file>", "Delete with confirmation"),
            ("rm-v <file>", "Delete with verbose output"),
            ("rm-iv <file>", "Delete interactive and verbose"),
            ("rm-d <file>", "Delete permanently"),
            ("rename <old> <new>", "Rename file/folder"),
            ("🟣 4) أوامر عرض الملفات (List / View)", ""),
            ("cat <file>", "Show file contents"),
            ("cat-n <file>", "Show with line numbers"),
            ("cat-s <file>", "Squeeze blank lines"),
            ("cat-b <file>", "Number non-blank lines"),
            ("🟠 3) أوامر النظام (System)", ""),
            ("date", "Show current date"),
            ("time", "Show current time"),
            ("whoami", "Show current user"),
            ("systeminfo", "System information"),
            ("uname", "OS info"),
            ("state", "Internal system state"),
            ("🔴 5) إدارة العمليات (Processes)", ""),
            ("ps", "List running processes"),
            ("kill <pid>", "Kill a process"),
            ("free", "Show memory usage"),
            ("⚫ 6) أدوات لينكس المحاكاة (Advanced Tools)", ""),
            ("nano <file>", "Text editor (simulation)"),
            ("bash", "Start bash shell (simulation)"),
            ("chmod <perm> <file>", "Change permissions (simulation)"),
            ("🟠 7) أوامر النظام الإضافية", ""),
            ("shutdown", "Shutdown SmartOS"),
            ("restart", "Restart SmartOS"),
            ("echo <text>", "Print message"),
        ]
        self._print("SmartOS Terminal Commands:", "#00BFFF")
        self._print("═" * 50, "#444")
        for cmd, desc in cmds:
            if desc == "":
                self._print(f"\n{cmd}", "#00FF88")
            else:
                self._print(f"  {cmd:<25}{desc}", "#AAAAAA")
        self._print("")

    def _cmd_clear(self):
        self.output.clear()

    def _cmd_ls(self, args=None):
        if args is None:
            args = []
        show_all = "-a" in args
        long_format = "-l" in args
        self._print(f"  Contents of {self.cwd}:", "#00BFFF")
        for name, data in self.state.fs.items():
            if not show_all and name.startswith('.'):
                continue
            icon = "📁" if data["type"] == "folder" else "📄"
            if long_format:
                size = len(str(data))  # rough size
                self._print(f"    {icon}  {name:<20} {size} bytes", "#CCCCCC")
            else:
                self._print(f"    {icon}  {name}", "#CCCCCC")

    def _cmd_cd(self, args):
        if not args:
            self.cwd = "/"
            return
        target = args[0]
        if target == "..":
            self.cwd = "/"
        elif target in self.state.fs:
            self.cwd = f"/{target}"
        else:
            self._print(f"cd: {target}: No such directory", "#FF4444")

    def _cmd_mkdir(self, args):
        if not args:
            self._print("mkdir: missing operand", "#FF4444")
            return
        name = args[0]
        if name in self.state.fs:
            self._print(f"mkdir: {name}: already exists", "#FF4444")
        else:
            self.state.fs[name] = {"type": "folder", "children": {}}
            self._print(f"Directory '{name}' created.", "#00FF88")

    def _cmd_touch(self, args):
        if not args:
            self._print("touch: missing operand", "#FF4444")
            return
        name = args[0]
        folder = self.state.fs.get("Documents", {}).get("children", {})
        folder[name] = {"type": "file", "content": ""}
        self._print(f"File '{name}' created.", "#00FF88")

    def _cmd_del(self, args):
        if not args:
            self._print("rm: missing operand", "#FF4444")
            return
        flags = [arg for arg in args if arg.startswith('-')]
        files = [arg for arg in args if not arg.startswith('-')]
        interactive = "-i" in flags
        verbose = "-v" in flags
        direct = "-d" in flags
        for name in files:
            if name in self.state.fs:
                if interactive:
                    self._print(f"rm: remove '{name}'? (y/n) [simulated: proceeding]", "#FFA500")
                if direct:
                    del self.state.fs[name]
                    msg = f"Removed '{name}' permanently."
                else:
                    self.state.delete_to_recycle(name, self.state.fs.pop(name))
                    msg = f"'{name}' moved to Recycle Bin."
                if verbose or not interactive:
                    self._print(msg, "#FFA500")
            else:
                self._print(f"rm: {name}: not found", "#FF4444")

    def _cmd_rename(self, args):
        if len(args) < 2:
            self._print("rename: usage: rename <old> <new>", "#FF4444")
            return
        old, new = args[0], args[1]
        if old in self.state.fs:
            self.state.fs[new] = self.state.fs.pop(old)
            self._print(f"Renamed '{old}' → '{new}'", "#00FF88")
        else:
            self._print(f"rename: {old}: not found", "#FF4444")

    def _cmd_cat(self, args):
        if not args:
            self._print("cat: missing operand", "#FF4444")
            return
        file_name = args[-1]  # last arg is file
        flags = args[:-1]
        number_lines = "-n" in flags
        squeeze_blank = "-s" in flags
        number_non_blank = "-b" in flags
        # find file
        for folder in self.state.fs.values():
            if folder["type"] == "folder":
                f = folder["children"].get(file_name)
                if f:
                    content = f.get("content", "")
                    lines = content.split('\n')
                    output_lines = []
                    line_num = 1
                    prev_blank = False
                    for line in lines:
                        is_blank = line.strip() == ""
                        if squeeze_blank and is_blank and prev_blank:
                            continue
                        prev_blank = is_blank
                        if number_lines:
                            output_lines.append(f"{line_num:6}  {line}")
                            line_num += 1
                        elif number_non_blank and not is_blank:
                            output_lines.append(f"{line_num:6}  {line}")
                            line_num += 1
                        else:
                            output_lines.append(line)
                    self._print('\n'.join(output_lines), "#DDDDDD")
                    return
        self._print(f"cat: {file_name}: not found", "#FF4444")

    def _cmd_pwd(self):
        self._print(self.cwd, "#CCCCCC")

    def _cmd_echo(self, args):
        self._print(" ".join(args), "#CCCCCC")

    def _cmd_date(self):
        self._print(QDate.currentDate().toString("dddd, MMMM d, yyyy"), "#CCCCCC")

    def _cmd_time(self):
        self._print(QTime.currentTime().toString("hh:mm:ss AP"), "#CCCCCC")

    def _cmd_whoami(self):
        self._print(self.state.current_user or "unknown", "#00FF88")

    def _cmd_sysinfo(self):
        lines = [
            "OS Name:       SmartOS v1.0",
            "OS Type:       64-bit Simulated OS",
            f"Current User:  {self.state.get_display_name()} ({self.state.current_user})",
            f"Total RAM:     {self.state.total_ram} MB",
            f"Used RAM:      {self.state.used_ram} MB",
            f"Free RAM:      {self.state.total_ram - self.state.used_ram} MB",
            f"Processes:     {len(self.state.processes)}",
            f"Theme:         {self.state.theme}",
            f"Language:      {self.state.language}",
        ]
        self._print("System Information:", "#00BFFF")
        self._print("─" * 40, "#444")
        for l in lines:
            self._print(f"  {l}", "#CCCCCC")

    def _cmd_ps(self):
        self._print("  PID     NAME                     MEM (MB)", "#00BFFF")
        self._print("  " + "─" * 42, "#444")
        for p in self.state.processes:
            self._print(f"  {p['pid']:<8}{p['name']:<25}{p['memory']}", "#CCCCCC")

    def _cmd_kill(self, args):
        if not args:
            self._print("kill: missing PID", "#FF4444")
            return
        try:
            pid = int(args[0])
            self.state.remove_process(pid)
            self._print(f"Process {pid} terminated.", "#00FF88")
        except ValueError:
            self._print("kill: invalid PID", "#FF4444")

    def _cmd_free(self):
        used = self.state.used_ram
        total = self.state.total_ram
        free = total - used
        self._print(f"  Total:  {total} MB", "#00BFFF")
        self._print(f"  Used:   {used} MB", "#FFA500")
        self._print(f"  Free:   {free} MB", "#00FF88")

    def _cmd_uname(self):
        self._print("SmartOS 1.0.0 University Edition x86_64 PyQt6", "#CCCCCC")

    def _cmd_state(self):
        self._print("Internal State:", "#00BFFF")
        self._print("─" * 40, "#444")
        self._print(f"  Current User:  {self.state.current_user}", "#CCCCCC")
        self._print(f"  Theme:         {self.state.theme}", "#CCCCCC")
        self._print(f"  Language:      {self.state.language}", "#CCCCCC")
        self._print(f"  Total RAM:     {self.state.total_ram} MB", "#CCCCCC")
        self._print(f"  Used RAM:      {self.state.used_ram} MB", "#CCCCCC")
        self._print(f"  Processes:     {len(self.state.processes)}", "#CCCCCC")
        self._print(f"  File System:   {len(self.state.fs)} items", "#CCCCCC")

    def _cmd_nano(self, args):
        if not args:
            self._print("nano: missing file name", "#FF4444")
            return
        file_name = args[0]
        self._print(f"Opening {file_name} in nano (simulation)...", "#00FF88")
        # In a real implementation, this could open the text editor app
        # For now, just a message

    def _cmd_bash(self):
        self._print("Starting bash shell (simulation)...", "#00FF88")
        self._print("Type 'exit' to return to SmartOS terminal.", "#888888")
        # Could change prompt or something, but for simulation, just message

    def _cmd_chmod(self, args):
        if len(args) < 2:
            self._print("chmod: usage: chmod <permissions> <file>", "#FF4444")
            return
        perm, file_name = args[0], args[1]
        self._print(f"Changed permissions of {file_name} to {perm} (simulation)", "#00FF88")

    def _cmd_shutdown(self):
        self._print("Initiating shutdown...", "#FFA500")
        from PyQt6.QtCore import QTimer
        from PyQt6.QtWidgets import QApplication
        QTimer.singleShot(1500, QApplication.instance().quit)

    def _cmd_restart(self):
        self._print("Restarting SmartOS...", "#FFA500")
        from PyQt6.QtCore import QTimer
        def do_restart():
            from boot_screen import BootScreen
            # Find desktop
            for w in QApplication.instance().topLevelWidgets():
                w.close()
            boot = BootScreen(self.state)
            boot.show()
        from PyQt6.QtWidgets import QApplication
        QTimer.singleShot(1200, do_restart)

    def eventFilter(self, obj, event):
        from PyQt6.QtCore import QEvent
        from PyQt6.QtGui import QKeyEvent
        from PyQt6.QtCore import Qt
        if obj == self.cmd_input and event.type() == QEvent.Type.KeyPress:
            key = event.key()
            if key == Qt.Key.Key_Up:
                if self.history and self.history_idx < len(self.history) - 1:
                    self.history_idx += 1
                    self.cmd_input.setText(self.history[self.history_idx])
                return True
            elif key == Qt.Key.Key_Down:
                if self.history_idx > 0:
                    self.history_idx -= 1
                    self.cmd_input.setText(self.history[self.history_idx])
                elif self.history_idx == 0:
                    self.history_idx = -1
                    self.cmd_input.clear()
                return True
        return super().eventFilter(obj, event)
