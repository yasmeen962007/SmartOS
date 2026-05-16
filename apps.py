"""
SmartOS - Apps Dispatcher
Returns the correct app widget for each app type.
"""


def get_app_widget(app_type, state, desktop, extra=None):
    if app_type == "terminal":
        from app_terminal import TerminalApp
        return TerminalApp(state)

    elif app_type == "file_manager":
        from app_file_manager import FileManagerApp
        return FileManagerApp(state, extra)

    elif app_type == "text_editor":
        from app_text_editor import TextEditorApp
        return TextEditorApp(state)

    elif app_type == "calculator":
        from app_calculator import CalculatorApp
        return CalculatorApp(state)

    elif app_type == "settings":
        from app_settings import SettingsApp
        return SettingsApp(state, desktop)

    elif app_type == "task_manager":
        from app_task_manager import TaskManagerApp
        return TaskManagerApp(state)

    elif app_type == "recycle_bin":
        from app_recycle_bin import RecycleBinApp
        return RecycleBinApp(state)

    elif app_type == "browser":
        from app_browser import BrowserApp
        return BrowserApp(state)

    elif app_type == "paint":
        from app_paint import PaintApp
        return PaintApp(state)

    elif app_type == "calendar":
        from app_calendar import CalendarApp
        return CalendarApp(state)

    elif app_type == "notes":
        from app_notes import NotesApp
        return NotesApp(state)

    elif app_type == "about":
        from app_about import AboutApp
        return AboutApp(state)

    elif app_type == "io_devices":
        from app_io_devices import IODevicesApp
        return IODevicesApp(state)

    elif app_type == "wifi":
        from app_wifi import WiFiApp
        return WiFiApp(state)

    return None
