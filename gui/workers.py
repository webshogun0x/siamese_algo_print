"""
Worker Threads for GUI operations
Prevents GUI freezing during hardware/processing tasks.
"""

from PyQt5.QtCore import QThread, pyqtSignal
import time
import numpy as np
import threading

# Import hardware/logic after Qt to ensure proper initialization order
from fingerprint_capture import FingerprintCapture
from fingerprint_matcher import FingerprintMatcher
from servo_controller import ServoController
from logger import Logger

class VideoWorker(QThread):
    """Worker for continuous camera preview"""
    frame_ready = pyqtSignal(np.ndarray)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_running = True

    def run(self):
        capture = FingerprintCapture()
        while self._is_running:
            frame = capture.get_frame()
            if frame is not None:
                self.frame_ready.emit(frame)
            # Cap at ~30 FPS to save CPU
            time.sleep(0.03)

    def stop(self):
        self._is_running = False

class ScanWorker(QThread):
    """Worker for capturing and matching fingerprints (Verification)"""
    finished = pyqtSignal(dict)
    progress = pyqtSignal(str)
    image_ready = pyqtSignal(np.ndarray)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_running = True

    def run(self):
        start_time = time.time()
        try:
            self.progress.emit("Initializing scanner...")
            capture = FingerprintCapture()
            
            if not self._is_running: return

            self.progress.emit("Capturing fingerprint...")
            # capture_image handles LED and processing
            image = capture.capture_image()
            
            if not self._is_running: return

            if image is None:
                self.finished.emit({"matched": False, "error": "Capture failed"})
                return

            self.image_ready.emit(image)
            self.progress.emit("Matching fingerprint...")
            
            matcher = FingerprintMatcher()
            matched, info, score, mse = matcher.verify_fingerprint(image)
            
            if not self._is_running: return

            inference_time = time.time() - start_time
            result_str = "GRANTED" if matched else "DENIED"
            user_name = f"{info['firstname']} {info['lastname']} ({info['id']})" if matched and info else "Unknown"
            
            # Log the attempt
            Logger.log_access(
                user=user_name,
                score=score,
                mse=mse,
                inference_time=inference_time,
                result=result_str,
                comment=matcher.get_similarity_label(score)
            )
            
            result = {
                "matched": matched,
                "info": info,
                "score": score,
                "image": image
            }
            
            if matched:
                self.progress.emit(f"Access Granted: {info['firstname']}")
                servo = ServoController()
                threading.Thread(target=servo.unlock_door, daemon=True).start()
            else:
                self.progress.emit("Access Denied")
            
            self.finished.emit(result)
            
        except Exception as e:
            self.finished.emit({"matched": False, "error": str(e)})

    def stop(self):
        self._is_running = False

class CaptureWorker(QThread):
    """Worker for a single capture (for Registration)"""
    finished = pyqtSignal(object) # Returns np.ndarray or None
    progress = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_running = True

    def run(self):
        try:
            self.progress.emit("Initializing scanner...")
            capture = FingerprintCapture()
            
            if not self._is_running: return
            
            self.progress.emit("Capturing fingerprint...")
            # Registration also needs high quality image
            image = capture.capture_image()
            
            if not self._is_running: return
            self.finished.emit(image)
        except Exception as e:
            print(f"Capture error: {e}")
            self.finished.emit(None)

    def stop(self):
        self._is_running = False
