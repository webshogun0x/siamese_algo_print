"""
Register User Screen
Form: firstname, lastname, ID, finger type
Capture 3 images → show side by side → admin picks best → save
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QFrame,
    QMessageBox, QButtonGroup, QRadioButton
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QImage, QPixmap
import cv2
import numpy as np
import os

from gui.widgets import Sidebar, Header, Card
from gui.styles import (
    ACCENT_CYAN, ACCENT_RED, ACCENT_GREEN,
    BG_CARD, BG_CARD_DARK, TEXT_LIGHT, TEXT_WHITE
)
from gui.workers import CaptureWorker, VideoWorker

FINGER_TYPES = ["thumb", "index", "middle", "ring", "pinky"]


class CaptureSlot(QFrame):
    def __init__(self, number: int, parent=None):
        super().__init__(parent)
        self.setObjectName("card_dark")
        self.number = number
        self.image = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)
        self.preview = QLabel(f"Capture {number}")
        self.preview.setFixedSize(100, 90)
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setStyleSheet(
            f"background-color: #090e14; border-radius: 4px;"
            f"color: {TEXT_LIGHT}; font-size: 9px;"
        )
        self.radio = QRadioButton(f"Use #{number}")
        self.radio.setStyleSheet(f"color: {TEXT_LIGHT}; font-size: 9px;")
        self.radio.setEnabled(False)
        layout.addWidget(self.preview)
        layout.addWidget(self.radio, 0, Qt.AlignCenter)

    def set_image(self, image):
        self.image = image
        h, w = image.shape
        qimg = QImage(image.data, w, h, w, QImage.Format_Grayscale8)
        pix = QPixmap.fromImage(qimg).scaled(100, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.preview.setPixmap(pix)
        self.radio.setEnabled(True)
        self.radio.setStyleSheet(f"color: {ACCENT_CYAN}; font-size: 9px;")

    def clear(self):
        self.image = None
        self.preview.setText(f"Capture {self.number}")
        self.preview.setPixmap(QPixmap())
        self.radio.setEnabled(False)
        self.radio.setChecked(False)
        self.radio.setStyleSheet(f"color: {TEXT_LIGHT}; font-size: 9px;")


class RegisterUserScreen(QWidget):
    def __init__(self, app, parent=None):
        super().__init__(parent)
        self.app = app
        self.capture_worker = None
        self.video_worker = None
        self._build_ui()
        self._connect_sidebar()

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.sidebar = Sidebar()
        self.sidebar.set_active("register")
        root.addWidget(self.sidebar)
        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)
        self.header = Header("Register New User")
        content.addWidget(self.header)
        body = QHBoxLayout()
        body.setContentsMargins(10, 8, 10, 8)
        body.setSpacing(10)

        form_card = Card()
        form_card.setFixedWidth(180)
        form_title = QLabel("User Details")
        form_title.setObjectName("label_title")
        self.fn_input = QLineEdit(); self.fn_input.setPlaceholderText("e.g. John")
        self.ln_input = QLineEdit(); self.ln_input.setPlaceholderText("e.g. Doe")
        self.id_input = QLineEdit(); self.id_input.setPlaceholderText("e.g. 001")
        self.finger_combo = QComboBox(); self.finger_combo.addItems(FINGER_TYPES)
        for w in [form_title, QLabel("First Name"), self.fn_input, QLabel("Last Name"), self.ln_input, QLabel("User ID"), self.id_input, QLabel("Finger"), self.finger_combo]:
            form_card.layout().addWidget(w)
        form_card.layout().addStretch()
        body.addWidget(form_card)

        right = QVBoxLayout(); right.setSpacing(8)
        
        # Live Preview for help during registration
        self.live_preview = QLabel("Live Preview")
        self.live_preview.setFixedSize(140, 100)
        self.live_preview.setAlignment(Qt.AlignCenter)
        self.live_preview.setStyleSheet(f"background-color: {BG_CARD_DARK}; border-radius: 6px; color: {TEXT_LIGHT}; font-size: 9px;")
        
        cap_row = QHBoxLayout()
        cap_row.addWidget(QLabel("Fingerprint Captures"), 1)
        cap_row.addWidget(self.live_preview)
        right.addLayout(cap_row)

        slots_row = QHBoxLayout(); slots_row.setSpacing(8)
        self.slots = [CaptureSlot(i + 1) for i in range(3)]
        self.radio_group = QButtonGroup()
        for slot in self.slots: self.radio_group.addButton(slot.radio); slots_row.addWidget(slot)
        right.addLayout(slots_row)

        self.status_lbl = QLabel("Fill in user details then capture fingerprints")
        self.status_lbl.setObjectName("label_sub"); self.status_lbl.setAlignment(Qt.AlignCenter); self.status_lbl.setWordWrap(True)
        right.addWidget(self.status_lbl)

        btn_row = QHBoxLayout(); btn_row.setSpacing(8)
        self.capture_btn = QPushButton("📸  Capture"); self.capture_btn.setObjectName("btn_primary"); self.capture_btn.setFixedHeight(34); self.capture_btn.clicked.connect(self._on_capture)
        self.save_btn = QPushButton("💾  Save Best"); self.save_btn.setObjectName("btn_ghost"); self.save_btn.setFixedHeight(34); self.save_btn.setEnabled(False); self.save_btn.clicked.connect(self._on_save)
        cancel_btn = QPushButton("✕  Cancel"); cancel_btn.setObjectName("btn_danger"); cancel_btn.setFixedHeight(34); cancel_btn.clicked.connect(lambda: self.app.navigate("dashboard"))
        btn_row.addWidget(self.capture_btn); btn_row.addWidget(self.save_btn); btn_row.addWidget(cancel_btn)
        right.addLayout(btn_row); right.addStretch()
        body.addLayout(right, 1); content.addLayout(body, 1)
        wrapper = QWidget(); wrapper.setLayout(content); root.addWidget(wrapper, 1)

    def _connect_sidebar(self):
        self.sidebar.nav_home.connect(lambda: self.app.navigate("main"))
        self.sidebar.nav_dashboard.connect(lambda: self.app.navigate("dashboard"))
        self.sidebar.nav_logs.connect(lambda: self.app.navigate("logs"))
        self.sidebar.nav_settings.connect(lambda: self.app.navigate("settings"))

    def showEvent(self, event):
        super().showEvent(event)
        self._start_video_feed()

    def hideEvent(self, event):
        super().hideEvent(event)
        self._stop_video_feed()

    def _start_video_feed(self):
        if self.video_worker is None:
            self.video_worker = VideoWorker()
            self.video_worker.frame_ready.connect(self._update_live_preview)
            self.video_worker.start()

    def _stop_video_feed(self):
        if self.video_worker:
            self.video_worker.stop(); self.video_worker.wait(); self.video_worker = None
            self.live_preview.setText("Live Preview")

    def _update_live_preview(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        pix = QPixmap.fromImage(qimg).scaled(self.live_preview.width(), self.live_preview.height(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.live_preview.setPixmap(pix)

    def _validate_form(self) -> bool:
        if not self.fn_input.text().strip(): self._set_status("First name is required", ACCENT_RED); return False
        if not self.ln_input.text().strip(): self._set_status("Last name is required", ACCENT_RED); return False
        if not self.id_input.text().strip(): self._set_status("User ID is required", ACCENT_RED); return False
        return True

    def _on_capture(self):
        if not self._validate_form(): return
        done = sum(1 for s in self.slots if s.image is not None)
        if done >= 3: self._set_status("All 3 captures done.", ACCENT_CYAN); return
        self.capture_btn.setEnabled(False); self._set_status(f"Capturing #{done + 1}...", ACCENT_CYAN)
        self.capture_worker = CaptureWorker()
        self.capture_worker.progress.connect(lambda msg: self._set_status(msg, ACCENT_CYAN))
        self.capture_worker.finished.connect(lambda img: self._on_capture_finished(img, done))
        self.capture_worker.start()

    def _on_capture_finished(self, image, slot_idx):
        self.capture_btn.setEnabled(True)
        if image is not None:
            self.slots[slot_idx].set_image(image); done = slot_idx + 1
            if done < 3: self._set_status(f"Capture {done}/3 done.", ACCENT_GREEN)
            else: self._set_status("All 3 captured!", ACCENT_GREEN); self.save_btn.setEnabled(True); self.slots[0].radio.setChecked(True)
        else: self._set_status("Capture failed.", ACCENT_RED)

    def _on_save(self):
        selected = next((s for s in self.slots if s.radio.isChecked() and s.image is not None), None)
        if selected is None: self._set_status("Select a capture", ACCENT_RED); return
        from config import FINGERPRINT_DIR
        fn = self.fn_input.text().strip().lower(); ln = self.ln_input.text().strip().lower(); uid = self.id_input.text().strip().zfill(3); finger = self.finger_combo.currentText()
        filename = f"{fn}_{ln}_{uid}_{finger}.jpg"; save_path = FINGERPRINT_DIR / filename
        if save_path.exists():
            if QMessageBox.question(self, "Overwrite?", f"Overwrite {filename}?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.No: return
        cv2.imwrite(str(save_path), selected.image)
        QMessageBox.information(self, "Saved", f"Saved as {filename}")
        self.reset(); self.app.navigate("dashboard")

    def _set_status(self, msg: str, color: str):
        self.status_lbl.setText(msg); self.status_lbl.setStyleSheet(f"color: {color}; font-size: 10px;")

    def reset(self):
        self.fn_input.clear(); self.ln_input.clear(); self.id_input.clear(); self.finger_combo.setCurrentIndex(0)
        for slot in self.slots: slot.clear()
        self.save_btn.setEnabled(False); self._set_status("Fill in details then capture", TEXT_LIGHT)
