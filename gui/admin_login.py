"""
Admin Login Screen
Centered card with password input
Matches Admin_login.png design
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QFrame
)
from PyQt5.QtCore import Qt
from gui.styles import (
    ACCENT_CYAN, ACCENT_RED, BG_CARD, BG_CARD_DARK,
    TEXT_LIGHT, TEXT_WHITE, BG_DARK
)
from gui.widgets import Header


DEFAULT_PASSWORD = "admin1234"
_PASSWORD_FILE = None   # set at runtime from config


def _get_password_file():
    from config import DATA_DIR
    return DATA_DIR / "admin_pass.txt"

def _load_password() -> str:
    f = _get_password_file()
    if f.exists():
        return f.read_text().strip()
    return DEFAULT_PASSWORD

def _save_password(new_pw: str):
    _get_password_file().write_text(new_pw)

class AdminLoginScreen(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.header = Header("Admin Login")
        root.addWidget(self.header)

        # Centered login card
        center = QHBoxLayout()
        center.setContentsMargins(20, 10, 20, 10)

        # Left: fingerprint icon area (matches design left panel)
        left_panel = QFrame()
        left_panel.setObjectName("card")
        left_panel.setFixedWidth(140)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setAlignment(Qt.AlignCenter)
        left_layout.setSpacing(8)

        fp_icon = QLabel("🔐")
        fp_icon.setAlignment(Qt.AlignCenter)
        fp_icon.setStyleSheet("font-size: 36px;")

        fp_lbl = QLabel("Admin Access")
        fp_lbl.setObjectName("label_title")
        fp_lbl.setAlignment(Qt.AlignCenter)

        fp_sub = QLabel("Enter password\nto continue")
        fp_sub.setObjectName("label_sub")
        fp_sub.setAlignment(Qt.AlignCenter)
        fp_sub.setWordWrap(True)

        left_layout.addStretch()
        left_layout.addWidget(fp_icon)
        left_layout.addWidget(fp_lbl)
        left_layout.addWidget(fp_sub)
        left_layout.addStretch()

        # Right: password form (matches design right panel with P cells)
        right_panel = QFrame()
        right_panel.setObjectName("card_dark")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(16, 16, 16, 16)
        right_layout.setSpacing(10)

        pw_lbl = QLabel("Password")
        pw_lbl.setObjectName("label_sub")

        self.pw_input = QLineEdit()
        self.pw_input.setEchoMode(QLineEdit.Password)
        self.pw_input.setPlaceholderText("Enter admin password")
        self.pw_input.returnPressed.connect(self._on_login)

        self.error_lbl = QLabel("")
        self.error_lbl.setObjectName("label_red")
        self.error_lbl.setAlignment(Qt.AlignCenter)
        self.error_lbl.setFixedHeight(16)

        login_btn = QPushButton("LOGIN")
        login_btn.setObjectName("btn_primary")
        login_btn.clicked.connect(self._on_login)
        login_btn.setCursor(Qt.PointingHandCursor)

        back_btn = QPushButton("← Back")
        back_btn.setObjectName("btn_ghost")
        back_btn.clicked.connect(lambda: self.app.navigate("main"))
        back_btn.setCursor(Qt.PointingHandCursor)

        right_layout.addStretch()
        right_layout.addWidget(pw_lbl)
        right_layout.addWidget(self.pw_input)
        right_layout.addWidget(self.error_lbl)
        right_layout.addWidget(login_btn)
        right_layout.addWidget(back_btn)
        right_layout.addStretch()

        center.addWidget(left_panel)
        center.addSpacing(10)
        center.addWidget(right_panel, 1)

        root.addLayout(center, 1)

    def _on_login(self):
        entered = self.pw_input.text()
        if entered == _load_password():
            self.error_lbl.setText("")
            self.pw_input.clear()
            self.app.navigate("dashboard")
        else:
            self.error_lbl.setText("Incorrect password")
            self.pw_input.clear()
            self.pw_input.setFocus()

    def reset(self):
        self.pw_input.clear()
        self.error_lbl.setText("")
