"""
Fingerprint Access Control System
Entry point - wires all GUI screens together
Target: 480x320 (3.5" touchscreen)
"""

import os
import sys

# Fix for OpenCV vs PyQt5 conflict: disable OpenCV's Qt plugins
# This must be done BEFORE any PyQt or CV2 imports
os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = ""
os.environ["OPENCV_VIDEOIO_PRIORITY_MSMF"] = "0"

from PyQt5.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt5.QtCore import Qt

from gui.styles import STYLESHEET
from gui.main_screen import MainScreen
from gui.admin_login import AdminLoginScreen
from gui.admin_dashboard import AdminDashboardScreen
from gui.admin_settings import AdminSettingsScreen
from gui.access_logs import AccessLogsScreen
from gui.register_user import RegisterUserScreen


class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fingerprint Access Control")
        self.setFixedSize(480, 320)
        self.setStyleSheet(STYLESHEET)

        # Uncomment for actual touchscreen deployment:
        # self.showFullScreen()

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # All screens receive self (App) for navigation
        self._screens = {
            "main":       MainScreen(self),
            "admin_login": AdminLoginScreen(self),
            "dashboard":  AdminDashboardScreen(self),
            "settings":   AdminSettingsScreen(self),
            "logs":       AccessLogsScreen(self),
            "register":   RegisterUserScreen(self),
        }

        for screen in self._screens.values():
            self.stack.addWidget(screen)

        self.navigate("main")

    def navigate(self, name: str):
        """Switch to a named screen, with pre-show refresh where needed."""
        screen = self._screens.get(name)
        if screen is None:
            return

        # Pre-show hooks
        if name == "main":
            screen.reset()
        elif name == "admin_login":
            screen.reset()
        elif name == "dashboard":
            screen.refresh()
        elif name == "settings":
            screen.refresh()
        elif name == "logs":
            screen.load_logs()
        elif name == "register":
            screen.reset()

        self.stack.setCurrentWidget(screen)

    def closeEvent(self, event):
        """Clean up hardware resources before closing"""
        try:
            from fingerprint_capture import FingerprintCapture
            from servo_controller import ServoController
            # Only cleanup if instances were actually created
            if FingerprintCapture._instance:
                FingerprintCapture().cleanup()
            if ServoController._instance:
                ServoController().cleanup()
        except Exception as e:
            print(f"Cleanup error: {e}")
        event.accept()


def main():
    # Performance optimization for Pi
    if os.uname().machine.startswith('arm') or os.uname().machine.startswith('aarch64'):
        os.environ["QT_QPA_PLATFORM"] = "xcb" # or "eglfs" for better performance without X

    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    
    # Global exception handler to prevent silent crashes
    sys.excepthook = lambda cls, val, tb: print(f"Fatal Error: {val}")

    window = App()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
