"""
Access Logs Screen
Sidebar | Header | Date filter | Scrollable log table | Export / Clear
Matches Access_logs.png design
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QComboBox, QMessageBox, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from datetime import date, datetime, timedelta
from pathlib import Path
from gui.widgets import Sidebar, Header, Card
from gui.styles import (
    ACCENT_CYAN, ACCENT_RED, ACCENT_GREEN,
    BG_CARD, TEXT_LIGHT, TEXT_WHITE
)

LOG_LIMIT_LINES = 500   # prompt to clear when log exceeds this


class AccessLogsScreen(QWidget):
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
        self.sidebar.set_active("logs")
        root.addWidget(self.sidebar)

        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)

        self.header = Header("Access Logs")
        content.addWidget(self.header)

        body = QVBoxLayout()
        body.setContentsMargins(10, 8, 10, 8)
        body.setSpacing(8)

        # ── Filter + action bar ───────────────────────────────────────────────
        bar = QHBoxLayout()
        bar.setSpacing(8)

        filter_lbl = QLabel("Period:")
        filter_lbl.setObjectName("label_sub")
        filter_lbl.setFixedWidth(36)

        self.period_combo = QComboBox()
        self.period_combo.addItems(["Today", "Last 7 days", "Last 30 days"])
        self.period_combo.setFixedWidth(110)
        self.period_combo.currentIndexChanged.connect(self.load_logs)

        self.count_lbl = QLabel("0 records")
        self.count_lbl.setObjectName("label_sub")

        export_btn = QPushButton("📄 Export PDF")
        export_btn.setObjectName("btn_ghost")
        export_btn.setFixedHeight(28)
        export_btn.clicked.connect(self._export)
        export_btn.setCursor(Qt.PointingHandCursor)

        clear_btn = QPushButton("🗑️ Clear")
        clear_btn.setObjectName("btn_danger")
        clear_btn.setFixedHeight(28)
        clear_btn.clicked.connect(self._clear)
        clear_btn.setCursor(Qt.PointingHandCursor)

        bar.addWidget(filter_lbl)
        bar.addWidget(self.period_combo)
        bar.addWidget(self.count_lbl)
        bar.addStretch()
        bar.addWidget(export_btn)
        bar.addWidget(clear_btn)

        body.addLayout(bar)

        # ── Log table ─────────────────────────────────────────────────────────
        # Columns: User | Timestamp | Similarity% | MSE | Inf.Time | Memory | Comment | Result
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "User", "Timestamp", "Sim%", "MSE", "Inf(s)", "Mem(MB)", "Comment", "Result"
        ])
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(6, QHeaderView.Stretch)
        hdr.setSectionResizeMode(7, QHeaderView.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet(
            self.table.styleSheet() +
            f"QTableWidget {{ alternate-background-color: #0e141a; }}"
        )

        body.addWidget(self.table, 1)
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

    def load_logs(self):
        from config import LOGS_DIR

        idx = self.period_combo.currentIndex()
        days = [1, 7, 30][idx]

        self.table.setRowCount(0)
        total = 0

        for i in range(days):
            d = date.today() - timedelta(days=i)
            log_file = LOGS_DIR / f"access_log_{d.strftime('%Y_%m_%d')}.txt"
            if not log_file.exists():
                continue

            lines = log_file.read_text().splitlines()
            total += len(lines)

            for line in lines:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) < 8:
                    continue
                row = self.table.rowCount()
                self.table.insertRow(row)

                for col, val in enumerate(parts[:8]):
                    item = QTableWidgetItem(val)
                    item.setTextAlignment(Qt.AlignCenter)

                    # Color result column
                    if col == 7:
                        item.setForeground(
                            QColor(ACCENT_GREEN if "GRANTED" in val else ACCENT_RED)
                        )
                    self.table.setItem(row, col, item)

        self.count_lbl.setText(f"{total} records")

        # Prompt if over limit
        if total > LOG_LIMIT_LINES:
            self._prompt_log_limit(total)

    def _prompt_log_limit(self, count: int):
        reply = QMessageBox.question(
            self, "Log Limit Reached",
            f"You have {count} log entries (limit: {LOG_LIMIT_LINES}).\n"
            "Delete logs older than 30 days?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._delete_old_logs(days=30)

    def _delete_old_logs(self, days: int):
        from config import LOGS_DIR
        cutoff = date.today() - timedelta(days=days)
        for f in LOGS_DIR.glob("access_log_*.txt"):
            try:
                parts = f.stem.replace("access_log_", "").split("_")
                file_date = date(int(parts[0]), int(parts[1]), int(parts[2]))
                if file_date < cutoff:
                    f.unlink()
            except Exception:
                continue
        self.load_logs()

    def _export(self):
        from report_generator import ReportGenerator
        idx = self.period_combo.currentIndex()
        days = [1, 7, 30][idx]
        rg = ReportGenerator()
        path = rg.export_report(days=days)
        QMessageBox.information(self, "Export", f"Report saved:\n{path}")

    def _clear(self):
        reply = QMessageBox.question(
            self, "Clear Logs",
            "Delete ALL displayed log entries?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            from config import LOGS_DIR
            idx = self.period_combo.currentIndex()
            days = [1, 7, 30][idx]
            for i in range(days):
                d = date.today() - timedelta(days=i)
                f = LOGS_DIR / f"access_log_{d.strftime('%Y_%m_%d')}.txt"
                if f.exists():
                    f.unlink()
            self.load_logs()
