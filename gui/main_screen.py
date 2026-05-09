"""
Main Screen
Layout: Sidebar (70px) | Camera preview | Result panel
Matches Main_Screen.png design
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt5.QtGui import QImage, QPixmap, QFont
import cv2
import numpy as np

from gui.widgets import Sidebar, Header, Card
from gui.styles import (
    ACCENT_CYAN, ACCENT_RED, ACCENT_GREEN,
    BG_CARD, BG_CARD_DARK, TEXT_LIGHT, TEXT_WHITE
)
from gui.workers import ScanWorker, VideoWorker

class MainScreen(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self.scan_worker = None
        self.video_worker = None
        self._build_ui()
        self._connect_sidebar()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.set_active("home")
        root.addWidget(self.sidebar)

        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)

        self.header = Header("Fingerprint Access Control")
        content.addWidget(self.header)

        body = QHBoxLayout()
        body.setContentsMargins(10, 10, 10, 10)
        body.setSpacing(10)

        # ── Left: camera preview ──────────────────────────────────────────────
        cam_card = Card()
        cam_card.setFixedWidth(200)

        cam_title = QLabel("Live Scanner Feed")
        cam_title.setObjectName("label_sub")

        self.cam_view = QLabel()
        self.cam_view.setFixedSize(180, 160)
        self.cam_view.setAlignment(Qt.AlignCenter)
        self.cam_view.setStyleSheet(
            f"background-color: {BG_CARD_DARK}; border-radius: 6px;"
            f"color: {TEXT_LIGHT}; font-size: 10px;"
        )
        self.cam_view.setText("Live Feed Inactive")

        self.processed_view = QLabel()
        self.processed_view.setFixedSize(180, 140)
        self.processed_view.setAlignment(Qt.AlignCenter)
        self.processed_view.setStyleSheet(
            f"background-color: {BG_CARD_DARK}; border-radius: 6px;"
            f"color: {TEXT_LIGHT}; font-size: 9px;"
        )
        self.processed_view.setText("Pre-processed Output")

        cam_card.layout().addWidget(cam_title)
        cam_card.layout().addWidget(self.cam_view)
        cam_card.layout().addWidget(self.processed_view)
        cam_card.layout().addStretch()
        body.addWidget(cam_card)

        # ── Right: scan + result ──────────────────────────────────────────────
        right = QVBoxLayout()
        right.setSpacing(8)

        self.status_lbl = QLabel("● READY")
        self.status_lbl.setAlignment(Qt.AlignCenter)
        self.status_lbl.setStyleSheet(
            f"color: {ACCENT_CYAN}; font-size: 11px; font-weight: bold;"
            f"background-color: {BG_CARD}; border-radius: 6px; padding: 6px;"
        )

        self.scan_btn = QPushButton("SCAN FINGERPRINT")
        self.scan_btn.setObjectName("btn_primary")
        self.scan_btn.setFixedHeight(52)
        self.scan_btn.setCursor(Qt.PointingHandCursor)
        self.scan_btn.clicked.connect(self._on_scan)

        result_card = Card()
        result_card.setFixedHeight(120)

        self.result_icon = QLabel("👆")
        self.result_icon.setAlignment(Qt.AlignCenter)
        self.result_icon.setStyleSheet("font-size: 28px;")

        self.result_lbl = QLabel("Place finger on scanner")
        self.result_lbl.setObjectName("label_sub")
        self.result_lbl.setAlignment(Qt.AlignCenter)
        self.result_lbl.setWordWrap(True)

        self.user_lbl = QLabel("")
        self.user_lbl.setAlignment(Qt.AlignCenter)
        self.user_lbl.setStyleSheet(f"color: {TEXT_LIGHT}; font-size: 10px;")

        result_card.layout().addWidget(self.result_icon)
        result_card.layout().addWidget(self.result_lbl)
        result_card.layout().addWidget(self.user_lbl)

        sim_row = QHBoxLayout()
        sim_lbl = QLabel("Match:")
        sim_lbl.setObjectName("label_sub")
        sim_lbl.setFixedWidth(40)

        self.sim_bar_bg = QFrame()
        self.sim_bar_bg.setFixedHeight(8)
        self.sim_bar_bg.setStyleSheet(
            f"background-color: {BG_CARD_DARK}; border-radius: 4px;"
        )
        self.sim_bar_bg.setMinimumWidth(80)

        self.sim_bar = QFrame(self.sim_bar_bg)
        self.sim_bar.setFixedHeight(8)
        self.sim_bar.setStyleSheet(
            f"background-color: {ACCENT_CYAN}; border-radius: 4px;"
        )
        self.sim_bar.setFixedWidth(0)

        self.sim_pct = QLabel("0%")
        self.sim_pct.setObjectName("label_cyan")
        self.sim_pct.setFixedWidth(32)
        self.sim_pct.setAlignment(Qt.AlignRight)

        sim_row.addWidget(sim_lbl)
        sim_row.addWidget(self.sim_bar_bg, 1)
        sim_row.addWidget(self.sim_pct)

        right.addWidget(self.status_lbl)
        right.addWidget(self.scan_btn)
        right.addWidget(result_card)
        right.addLayout(sim_row)
        right.addStretch()

        body.addLayout(right, 1)
        content.addLayout(body, 1)

        root_widget = QWidget()
        root_widget.setLayout(content)
        root.addWidget(root_widget, 1)

    def _connect_sidebar(self):
        self.sidebar.nav_dashboard.connect(lambda: self.app.navigate("admin_login"))
        self.sidebar.nav_register.connect(lambda: self.app.navigate("admin_login"))
        self.sidebar.nav_logs.connect(lambda: self.app.navigate("admin_login"))
        self.sidebar.nav_settings.connect(lambda: self.app.navigate("admin_login"))

    def showEvent(self, event):
        super().showEvent(event)
        self._start_video_feed()

    def hideEvent(self, event):
        super().hideEvent(event)
        self._stop_video_feed()

    def _start_video_feed(self):
        if self.video_worker is None:
            self.video_worker = VideoWorker()
            self.video_worker.frame_ready.connect(self.update_camera_frame)
            self.video_worker.start()

    def _stop_video_feed(self):
        if self.video_worker:
            self.video_worker.stop()
            self.video_worker.wait()
            self.video_worker = None
            self.cam_view.setText("Live Feed Paused")

    def update_camera_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        pix = QPixmap.fromImage(qimg).scaled(
            self.cam_view.width(), self.cam_view.height(),
            Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.cam_view.setPixmap(pix)

    def _on_scan(self):
        self.scan_btn.setEnabled(False)
        self._set_status("SCANNING...", ACCENT_CYAN)
        self.result_icon.setText("⏳")
        self.result_lbl.setText("Capturing high-res scan...")
        self.user_lbl.setText("")
        self.sim_bar.setFixedWidth(0)
        self.sim_pct.setText("0%")

        self.scan_worker = ScanWorker()
        self.scan_worker.progress.connect(self._update_progress)
        self.scan_worker.image_ready.connect(self._update_processed_image)
        self.scan_worker.finished.connect(self._on_scan_finished)
        self.scan_worker.start()

    def _update_progress(self, msg):
        self.result_lbl.setText(msg)

    def _update_processed_image(self, image):
        h, w = image.shape
        qimg = QImage(image.data, w, h, w, QImage.Format_Grayscale8)
        pix = QPixmap.fromImage(qimg).scaled(
            self.processed_view.width(), self.processed_view.height(),
            Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.processed_view.setPixmap(pix)

    def _on_scan_finished(self, result):
        if "error" in result:
            self._show_result(False, f"Error: {result['error']}", "")
        else:
            matched = result["matched"]
            info = result["info"]
            score = result["score"]
            if matched:
                user_name = f"{info['firstname']} {info['lastname']}"
                self._show_result(True, "Access Granted", user_name)
            else:
                self._show_result(False, "Access Denied", "Unauthorized")
            self._update_sim_bar(score)
        QTimer.singleShot(5000, self._reset_scan)

    def _show_result(self, granted: bool, message: str, user: str):
        if granted:
            self.result_icon.setText("✅")
            self.result_lbl.setStyleSheet(f"color: {ACCENT_GREEN}; font-weight: bold;")
            self._set_status("ACCESS GRANTED", ACCENT_GREEN)
        else:
            self.result_icon.setText("❌")
            self.result_lbl.setStyleSheet(f"color: {ACCENT_RED}; font-weight: bold;")
            self._set_status("ACCESS DENIED", ACCENT_RED)
        self.result_lbl.setText(message)
        self.user_lbl.setText(user.title() if user else "")

    def _update_sim_bar(self, pct: float):
        self.sim_pct.setText(f"{pct:.0f}%")
        bar_w = int(self.sim_bar_bg.width() * min(pct, 100) / 100)
        self.sim_bar.setFixedWidth(max(0, bar_w))
        color = ACCENT_GREEN if pct >= 90 else ACCENT_RED
        self.sim_bar.setStyleSheet(f"background-color: {color}; border-radius: 4px;")

    def _set_status(self, text: str, color: str):
        self.status_lbl.setText(f"● {text}")
        self.status_lbl.setStyleSheet(
            f"color: {color}; font-size: 11px; font-weight: bold;"
            f"background-color: {BG_CARD}; border-radius: 6px; padding: 6px;"
        )

    def _reset_scan(self):
        self._set_status("READY", ACCENT_CYAN)
        self.result_icon.setText("👆")
        self.result_lbl.setText("Place finger on scanner")
        self.result_lbl.setStyleSheet(f"color: {TEXT_LIGHT};")
        self.user_lbl.setText("")
        self.sim_bar.setFixedWidth(0)
        self.sim_pct.setText("0%")
        self.scan_btn.setEnabled(True)

    def reset(self):
        self._reset_scan()
