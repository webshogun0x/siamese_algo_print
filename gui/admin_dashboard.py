"""
Admin Dashboard Screen
Sidebar | Header | Stat cards | Recent activity | Quick actions
Matches Admin_dashboard.png design
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QTableWidget, QTableWidgetItem,
    QHeaderView, QSizePolicy
)
from PyQt5.QtCore import Qt
from datetime import datetime, date
from gui.widgets import Sidebar, Header, Card, StatCard
from gui.styles import (
    ACCENT_CYAN, ACCENT_RED, ACCENT_GREEN,
    BG_CARD, BG_CARD_DARK, TEXT_LIGHT, TEXT_WHITE
)


class AdminDashboardScreen(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self._build_ui()
        self._connect_sidebar()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.set_active("dashboard")
        root.addWidget(self.sidebar)

        # Content
        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)

        self.header = Header("Admin Dashboard")
        content.addWidget(self.header)

        body = QVBoxLayout()
        body.setContentsMargins(10, 8, 10, 8)
        body.setSpacing(8)

        # ── Stat cards row ────────────────────────────────────────────────────
        stats_row = QHBoxLayout()
        stats_row.setSpacing(8)

        self.stat_total   = StatCard("Total Users", "0", ACCENT_CYAN)
        self.stat_today   = StatCard("Today's Access", "0", ACCENT_GREEN)
        self.stat_denied  = StatCard("Denied Today", "0", ACCENT_RED)

        for card in [self.stat_total, self.stat_today, self.stat_denied]:
            stats_row.addWidget(card)

        body.addLayout(stats_row)

        # ── Recent activity table ─────────────────────────────────────────────
        table_card = Card()

        table_hdr = QHBoxLayout()
        table_title = QLabel("Recent Activity")
        table_title.setObjectName("label_title")
        table_hdr.addWidget(table_title)
        table_hdr.addStretch()

        view_all_btn = QPushButton("View All →")
        view_all_btn.setObjectName("btn_ghost")
        view_all_btn.setFixedHeight(24)
        view_all_btn.clicked.connect(lambda: self.app.navigate("logs"))
        table_hdr.addWidget(view_all_btn)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["User", "Time", "Similarity", "Result"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setFixedHeight(110)

        table_card.layout().addLayout(table_hdr)
        table_card.layout().addWidget(self.table)
        body.addWidget(table_card)

        # ── Quick actions row ─────────────────────────────────────────────────
        actions_card = Card()
        actions_title = QLabel("Quick Actions")
        actions_title.setObjectName("label_title")
        actions_card.layout().addWidget(actions_title)

        actions_row = QHBoxLayout()
        actions_row.setSpacing(8)

        btn_register = QPushButton("➕  Register User")
        btn_register.setObjectName("btn_primary")
        btn_register.clicked.connect(lambda: self.app.navigate("register"))
        btn_register.setCursor(Qt.PointingHandCursor)

        btn_export = QPushButton("📄  Export Report")
        btn_export.setObjectName("btn_ghost")
        btn_export.clicked.connect(self._export_report)
        btn_export.setCursor(Qt.PointingHandCursor)

        btn_clear = QPushButton("🗑️  Clear Logs")
        btn_clear.setObjectName("btn_danger")
        btn_clear.clicked.connect(self._clear_logs)
        btn_clear.setCursor(Qt.PointingHandCursor)

        btn_logout = QPushButton("🔒  Logout")
        btn_logout.setObjectName("btn_ghost")
        btn_logout.clicked.connect(lambda: self.app.navigate("main"))
        btn_logout.setCursor(Qt.PointingHandCursor)

        for btn in [btn_register, btn_export, btn_clear, btn_logout]:
            btn.setFixedHeight(32)
            actions_row.addWidget(btn)

        actions_card.layout().addLayout(actions_row)
        body.addWidget(actions_card)
        body.addStretch()

        content.addLayout(body, 1)

        wrapper = QWidget()
        wrapper.setLayout(content)
        root.addWidget(wrapper, 1)

    def _connect_sidebar(self):
        self.sidebar.nav_home.connect(lambda: self.app.navigate("main"))
        self.sidebar.nav_dashboard.connect(lambda: self.app.navigate("dashboard"))
        self.sidebar.nav_register.connect(lambda: self.app.navigate("register"))
        self.sidebar.nav_logs.connect(lambda: self.app.navigate("logs"))
        self.sidebar.nav_settings.connect(lambda: self.app.navigate("settings"))

    def refresh(self):
        """Reload stats and recent activity from log files."""
        self._load_stats()
        self._load_recent()

    def _load_stats(self):
        from config import FINGERPRINT_DIR, LOGS_DIR
        import os

        # Count registered users (unique firstname_lastname_id)
        users = set()
        if FINGERPRINT_DIR.exists():
            for f in FINGERPRINT_DIR.iterdir():
                if f.suffix.lower() in ['.jpg', '.jpeg', '.bmp', '.png']:
                    parts = f.stem.split("_")
                    if len(parts) >= 3:
                        users.add("_".join(parts[:3]))
        self.stat_total.update_value(str(len(users)))

        # Count today's access from log
        today_str = date.today().strftime("%Y_%m_%d")
        log_file = LOGS_DIR / f"access_log_{today_str}.txt"
        granted = denied = 0
        if log_file.exists():
            for line in log_file.read_text().splitlines():
                if "GRANTED" in line:
                    granted += 1
                elif "DENIED" in line:
                    denied += 1
        self.stat_today.update_value(str(granted))
        self.stat_denied.update_value(str(denied))

    def _load_recent(self):
        from config import LOGS_DIR
        today_str = date.today().strftime("%Y_%m_%d")
        log_file = LOGS_DIR / f"access_log_{today_str}.txt"

        self.table.setRowCount(0)
        if not log_file.exists():
            return

        lines = log_file.read_text().splitlines()
        # Show last 5 entries
        for line in reversed(lines[-5:]):
            parts = line.split("|")
            if len(parts) < 4:
                continue
            row = self.table.rowCount()
            self.table.insertRow(row)

            user_item = QTableWidgetItem(parts[0].strip())
            time_item = QTableWidgetItem(parts[1].strip())
            sim_item  = QTableWidgetItem(parts[2].strip())
            result    = parts[3].strip()

            result_item = QTableWidgetItem(result)
            result_item.setForeground(
                __import__('PyQt5.QtGui', fromlist=['QColor']).QColor(
                    ACCENT_GREEN if "GRANTED" in result else ACCENT_RED
                )
            )

            for col, item in enumerate([user_item, time_item, sim_item, result_item]):
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, col, item)

    def _export_report(self):
        from report_generator import ReportGenerator
        rg = ReportGenerator()
        path = rg.export_report()
        from PyQt5.QtWidgets import QMessageBox
        QMessageBox.information(self, "Export", f"Report saved to:\n{path}")

    def _clear_logs(self):
        from PyQt5.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self, "Clear Logs",
            "Delete today's access logs?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            from config import LOGS_DIR
            today_str = date.today().strftime("%Y_%m_%d")
            log_file = LOGS_DIR / f"access_log_{today_str}.txt"
            if log_file.exists():
                log_file.unlink()
            self.refresh()
