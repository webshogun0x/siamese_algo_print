"""
Admin Settings Screen
Sidebar | Header | Change password | System info | Reset
Matches Admin_settings.png design
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QFrame, QMessageBox
)
from PyQt5.QtCore import Qt
from gui.widgets import Sidebar, Header, Card
from gui.styles import (
    ACCENT_CYAN, ACCENT_RED, BG_CARD, BG_CARD_DARK,
    TEXT_LIGHT, TEXT_WHITE
)
from gui.admin_login import _load_password, _save_password, DEFAULT_PASSWORD


class AdminSettingsScreen(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self._build_ui()
        self._connect_sidebar()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.set_active("settings")
        root.addWidget(self.sidebar)

        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)

        self.header = Header("Settings")
        content.addWidget(self.header)

        body = QVBoxLayout()
        body.setContentsMargins(10, 8, 10, 8)
        body.setSpacing(8)

        # ── Change password card ──────────────────────────────────────────────
        pw_card = Card()
        pw_title = QLabel("Change Password")
        pw_title.setObjectName("label_title")
        pw_card.layout().addWidget(pw_title)

        form = QHBoxLayout()
        form.setSpacing(8)

        left_form = QVBoxLayout()
        left_form.setSpacing(6)

        cur_lbl = QLabel("Current Password")
        cur_lbl.setObjectName("label_sub")
        self.cur_pw = QLineEdit()
        self.cur_pw.setEchoMode(QLineEdit.Password)
        self.cur_pw.setPlaceholderText("Current password")

        new_lbl = QLabel("New Password")
        new_lbl.setObjectName("label_sub")
        self.new_pw = QLineEdit()
        self.new_pw.setEchoMode(QLineEdit.Password)
        self.new_pw.setPlaceholderText("New password (min 6 chars)")

        left_form.addWidget(cur_lbl)
        left_form.addWidget(self.cur_pw)
        left_form.addWidget(new_lbl)
        left_form.addWidget(self.new_pw)

        right_form = QVBoxLayout()
        right_form.setSpacing(6)

        conf_lbl = QLabel("Confirm New Password")
        conf_lbl.setObjectName("label_sub")
        self.conf_pw = QLineEdit()
        self.conf_pw.setEchoMode(QLineEdit.Password)
        self.conf_pw.setPlaceholderText("Confirm new password")

        self.pw_msg = QLabel("")
        self.pw_msg.setFixedHeight(16)
        self.pw_msg.setAlignment(Qt.AlignCenter)

        save_pw_btn = QPushButton("Save Password")
        save_pw_btn.setObjectName("btn_primary")
        save_pw_btn.setFixedHeight(30)
        save_pw_btn.clicked.connect(self._change_password)
        save_pw_btn.setCursor(Qt.PointingHandCursor)

        right_form.addWidget(conf_lbl)
        right_form.addWidget(self.conf_pw)
        right_form.addWidget(self.pw_msg)
        right_form.addWidget(save_pw_btn)

        form.addLayout(left_form, 1)
        form.addLayout(right_form, 1)
        pw_card.layout().addLayout(form)
        body.addWidget(pw_card)

        # ── System info card ──────────────────────────────────────────────────
        info_card = Card()
        info_title = QLabel("System Information")
        info_title.setObjectName("label_title")
        info_card.layout().addWidget(info_title)

        info_grid = QHBoxLayout()
        info_grid.setSpacing(8)

        self.info_users  = self._info_row("Registered Users", "0")
        self.info_logs   = self._info_row("Log Entries (30d)", "0")
        self.info_thresh = self._info_row("Match Threshold", "90%")

        for w in [self.info_users, self.info_logs, self.info_thresh]:
            info_grid.addWidget(w)

        info_card.layout().addLayout(info_grid)
        body.addWidget(info_card)

        # ── Danger zone card ──────────────────────────────────────────────────
        danger_card = Card()
        danger_card.setStyleSheet(
            f"#card {{ border: 1px solid {ACCENT_RED}; }}"
        )
        danger_title = QLabel("Danger Zone")
        danger_title.setObjectName("label_red")
        danger_card.layout().addWidget(danger_title)

        danger_row = QHBoxLayout()
        danger_row.setSpacing(8)

        reset_pw_btn = QPushButton("Reset Password to Default")
        reset_pw_btn.setObjectName("btn_danger")
        reset_pw_btn.setFixedHeight(30)
        reset_pw_btn.clicked.connect(self._reset_password)
        reset_pw_btn.setCursor(Qt.PointingHandCursor)

        clear_all_btn = QPushButton("Clear All Logs")
        clear_all_btn.setObjectName("btn_danger")
        clear_all_btn.setFixedHeight(30)
        clear_all_btn.clicked.connect(self._clear_all_logs)
        clear_all_btn.setCursor(Qt.PointingHandCursor)

        danger_row.addWidget(reset_pw_btn)
        danger_row.addWidget(clear_all_btn)
        danger_row.addStretch()
        danger_card.layout().addLayout(danger_row)
        body.addWidget(danger_card)
        body.addStretch()

        content.addLayout(body, 1)

        wrapper = QWidget()
        wrapper.setLayout(content)
        root.addWidget(wrapper, 1)

    def _info_row(self, label: str, value: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("card_dark")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(2)

        val_lbl = QLabel(value)
        val_lbl.setObjectName("label_cyan")
        val_lbl.setAlignment(Qt.AlignCenter)
        val_lbl.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {ACCENT_CYAN};")

        lbl = QLabel(label)
        lbl.setObjectName("label_sub")
        lbl.setAlignment(Qt.AlignCenter)

        layout.addWidget(val_lbl)
        layout.addWidget(lbl)

        # Store reference to value label for updates
        frame._val_lbl = val_lbl
        return frame

    def _connect_sidebar(self):
        self.sidebar.nav_home.connect(lambda: self.app.navigate("main"))
        self.sidebar.nav_dashboard.connect(lambda: self.app.navigate("dashboard"))
        self.sidebar.nav_register.connect(lambda: self.app.navigate("register"))
        self.sidebar.nav_logs.connect(lambda: self.app.navigate("logs"))
        self.sidebar.nav_settings.connect(lambda: self.app.navigate("settings"))

    def refresh(self):
        from config import FINGERPRINT_DIR, LOGS_DIR
        from datetime import date, timedelta

        users = set()
        if FINGERPRINT_DIR.exists():
            for f in FINGERPRINT_DIR.iterdir():
                if f.suffix.lower() in ['.jpg', '.jpeg', '.bmp', '.png']:
                    parts = f.stem.split("_")
                    if len(parts) >= 3:
                        users.add("_".join(parts[:3]))
        self.info_users._val_lbl.setText(str(len(users)))

        total = 0
        for i in range(30):
            d = date.today() - timedelta(days=i)
            f = LOGS_DIR / f"access_log_{d.strftime('%Y_%m_%d')}.txt"
            if f.exists():
                total += len(f.read_text().splitlines())
        self.info_logs._val_lbl.setText(str(total))

    def _change_password(self):
        cur = self.cur_pw.text()
        new = self.new_pw.text()
        conf = self.conf_pw.text()

        if cur != _load_password():
            self._set_pw_msg("Current password incorrect", ACCENT_RED)
            return
        if len(new) < 6:
            self._set_pw_msg("Min 6 characters required", ACCENT_RED)
            return
        if new != conf:
            self._set_pw_msg("Passwords do not match", ACCENT_RED)
            return

        _save_password(new)
        self._set_pw_msg("Password updated ✓", ACCENT_CYAN)
        self.cur_pw.clear()
        self.new_pw.clear()
        self.conf_pw.clear()

    def _set_pw_msg(self, msg: str, color: str):
        self.pw_msg.setText(msg)
        self.pw_msg.setStyleSheet(f"color: {color}; font-size: 10px;")

    def _reset_password(self):
        reply = QMessageBox.question(
            self, "Reset Password",
            f"Reset password to default '{DEFAULT_PASSWORD}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            _save_password(DEFAULT_PASSWORD)
            QMessageBox.information(self, "Reset", "Password reset to default.")

    def _clear_all_logs(self):
        reply = QMessageBox.question(
            self, "Clear All Logs",
            "Delete ALL log files permanently?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            from config import LOGS_DIR
            for f in LOGS_DIR.glob("access_log_*.txt"):
                f.unlink()
            QMessageBox.information(self, "Done", "All logs cleared.")
            self.refresh()
