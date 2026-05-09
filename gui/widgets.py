"""
Shared GUI widgets - Sidebar, Header, Cards
Reused across all screens
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QPixmap
from datetime import datetime
from gui.styles import ACCENT_CYAN, TEXT_LIGHT, BG_SIDEBAR


class SidebarButton(QPushButton):
    def __init__(self, icon_text, label, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar_btn")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 6, 4, 6)
        layout.setSpacing(2)

        self.icon_lbl = QLabel(icon_text)
        self.icon_lbl.setAlignment(Qt.AlignCenter)
        self.icon_lbl.setStyleSheet(f"font-size: 16px; background: transparent; color: inherit;")

        self.text_lbl = QLabel(label)
        self.text_lbl.setAlignment(Qt.AlignCenter)
        self.text_lbl.setStyleSheet(f"font-size: 8px; background: transparent; color: inherit;")
        self.text_lbl.setWordWrap(True)

        layout.addWidget(self.icon_lbl)
        layout.addWidget(self.text_lbl)
        self.setLayout(layout)
        self.setFixedHeight(56)
        self.setCursor(Qt.PointingHandCursor)

    def set_active(self, active: bool):
        self.setProperty("active", "true" if active else "false")
        self.style().unpolish(self)
        self.style().polish(self)


class Sidebar(QWidget):
    nav_home      = pyqtSignal()
    nav_dashboard = pyqtSignal()
    nav_register  = pyqtSignal()
    nav_logs      = pyqtSignal()
    nav_settings  = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(70)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 8, 4, 8)
        layout.setSpacing(2)

        # Logo / brand mark
        logo = QLabel("🔐")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet(f"font-size: 20px; color: {ACCENT_CYAN}; padding: 6px 0;")
        layout.addWidget(logo)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet(f"color: #1a2028;")
        layout.addWidget(divider)
        layout.addSpacing(4)

        # Nav buttons
        self.btn_home      = SidebarButton("🏠", "Home")
        self.btn_dashboard = SidebarButton("📊", "Dashboard")
        self.btn_register  = SidebarButton("➕", "Register")
        self.btn_logs      = SidebarButton("📋", "Logs")
        self.btn_settings  = SidebarButton("⚙️", "Settings")

        for btn in [self.btn_home, self.btn_dashboard, self.btn_register,
                    self.btn_logs, self.btn_settings]:
            btn.setObjectName("sidebar_btn")
            layout.addWidget(btn)

        layout.addStretch()

        self.btn_home.clicked.connect(self.nav_home)
        self.btn_dashboard.clicked.connect(self.nav_dashboard)
        self.btn_register.clicked.connect(self.nav_register)
        self.btn_logs.clicked.connect(self.nav_logs)
        self.btn_settings.clicked.connect(self.nav_settings)

        self._buttons = {
            "home": self.btn_home,
            "dashboard": self.btn_dashboard,
            "register": self.btn_register,
            "logs": self.btn_logs,
            "settings": self.btn_settings,
        }

    def set_active(self, name: str):
        for key, btn in self._buttons.items():
            btn.set_active(key == name)


class Header(QWidget):
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setObjectName("header")
        self.setFixedHeight(36)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)

        self.title_lbl = QLabel(title)
        self.title_lbl.setObjectName("header_title")

        self.time_lbl = QLabel()
        self.time_lbl.setObjectName("header_time")
        self.time_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        layout.addWidget(self.title_lbl)
        layout.addStretch()
        layout.addWidget(self.time_lbl)

        # Update clock every second
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)
        self._tick()

    def _tick(self):
        self.time_lbl.setText(datetime.now().strftime("%H:%M  %d %b %Y"))

    def set_title(self, title: str):
        self.title_lbl.setText(title)


class Card(QFrame):
    """Reusable card container"""
    def __init__(self, dark=False, parent=None):
        super().__init__(parent)
        self.setObjectName("card_dark" if dark else "card")
        self.setFrameShape(QFrame.NoFrame)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(10, 8, 10, 8)
        self._layout.setSpacing(6)

    def layout(self):
        return self._layout


class StatCard(QFrame):
    """Small stat display card used on dashboard"""
    def __init__(self, label: str, value: str, color: str = ACCENT_CYAN, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setFixedHeight(60)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(2)

        self.value_lbl = QLabel(value)
        self.value_lbl.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold;")
        self.value_lbl.setAlignment(Qt.AlignCenter)

        self.label_lbl = QLabel(label)
        self.label_lbl.setObjectName("label_sub")
        self.label_lbl.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.value_lbl)
        layout.addWidget(self.label_lbl)

    def update_value(self, value: str):
        self.value_lbl.setText(value)
