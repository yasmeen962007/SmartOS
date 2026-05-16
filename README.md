# SmartOS – University OS Simulator

A complete desktop operating system simulator built with **Python + PyQt6**.

---

## 🚀 How to Run

### 1. Install Python 3.10+
Download from https://www.python.org

### 2. Install Dependencies
```bash
pip install PyQt6
```

### 3. Run the Application
```bash
python main.py
```

---

## 👤 Default Login Accounts

| Username | Password    | Role  |
|----------|-------------|-------|
| admin    | admin123    | Admin |
| student  | student123  | User  |
| guest    | guest       | Guest |

---

## 📁 Project Files

| File                  | Description                            |
|-----------------------|----------------------------------------|
| `main.py`             | Entry point – launches SmartOS         |
| `state_manager.py`    | Global state (users, filesystem, RAM…) |
| `boot_screen.py`      | Animated boot screen with log messages |
| `login_screen.py`     | Multi-user login UI                    |
| `desktop.py`          | Main desktop environment + taskbar     |
| `start_menu.py`       | Windows-style start menu               |
| `app_window.py`       | Base app window (title bar, controls)  |
| `apps.py`             | App dispatcher                         |
| `app_terminal.py`     | Built-in terminal (20+ commands)       |
| `app_file_manager.py` | File manager with CRUD                 |
| `app_text_editor.py`  | Text editor with font controls         |
| `app_calculator.py`   | Full calculator                        |
| `app_settings.py`     | Settings (theme, wallpaper, account…)  |
| `app_task_manager.py` | Task manager with live stats           |
| `app_recycle_bin.py`  | Recycle bin (restore/delete)           |
| `app_browser.py`      | Simulated web browser                  |
| `app_paint.py`        | Drawing/paint application              |
| `app_calendar.py`     | Interactive calendar                   |
| `app_notes.py`        | Notes app with multi-note support      |
| `app_about.py`        | About SmartOS with live RAM meter      |
| `app_io_devices.py`   | I/O Device Manager                     |
| `app_wifi.py`         | WiFi Manager (simulated)               |
| `power_menu.py`       | Power options (shutdown/restart/sleep) |
| `lock_screen.py`      | Lock screen + sleep mode               |
| `notification_panel.py` | Notification center                 |

---

## ✨ Features

- 🖥️ Animated boot screen with log messages
- 🔐 Multi-user login (admin / student / guest)
- 🖱️ Full desktop with right-click context menu
- 📁 Create files/folders on desktop
- 🗑️ Recycle Bin (restore/delete permanently)
- 📋 Taskbar with start menu, clock, WiFi, volume
- 🪟 Window management (drag, resize, min/max/close)
- 📂 File manager with create/delete/rename/copy/paste
- 💻 Terminal with 20+ commands
- 🧮 Calculator
- 📝 Text editor with font controls
- 🎨 Paint app with brush/eraser/colors
- 📅 Calendar
- 📒 Notes (multi-note)
- ⚙️ Settings (theme, wallpaper, sound, account, security)
- 📋 Task Manager with live CPU/RAM charts
- 📱 I/O Device Manager
- 📶 WiFi Manager (simulated)
- 🌐 Simulated Browser
- 🔒 Lock Screen + Sleep Mode
- ⏻ Power Menu (shutdown/restart/sleep/logout)
- 🔔 Notification Center

---

## 🎨 UI Design

- Windows 11 + Linux hybrid aesthetic
- Dark mode glass-morphism
- Rounded corners + subtle shadows
- Smooth animations
- 5 wallpaper themes
- Accent color picker

---

## 🛠️ Technologies Used

- **Python 3.10+**
- **PyQt6** – UI Framework
- Standard library only (no external data deps)

---

## 📋 Terminal Commands

```
help        Show all commands
ls / dir    List files
cd <dir>    Change directory  
mkdir       Create directory
touch       Create file
del / rm    Delete file (to recycle bin)
rename      Rename file/folder
cat         View file contents
pwd         Print working directory
echo        Print text
ps          List processes
kill <pid>  End a process
free        Show memory usage
date        Current date
time        Current time
whoami      Current user
systeminfo  Full system info
uname       OS info
shutdown    Shut down SmartOS
restart     Restart SmartOS
```

---

*SmartOS v1.0.0 – University Edition*
