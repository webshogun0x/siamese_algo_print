"""
Fingerprint Capture Module - Optimized for FTIR Prism Setup
Handles camera control with Digital Zoom/ROI and preprocessing.
"""

import cv2
import numpy as np
import time
import threading
from pathlib import Path

try:
    from picamera2 import Picamera2
    import RPi.GPIO as GPIO
    PI_AVAILABLE = True
except ImportError:
    PI_AVAILABLE = False
    print("Running in development mode - Pi libraries not available")

from config import CAMERA_CONFIG, IMAGE_CONFIG, GPIO_CONFIG

class FingerprintCapture:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(FingerprintCapture, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized: return
        self.camera = None
        self.led_pin = GPIO_CONFIG['led_pin']
        self.setup_hardware()
        self._initialized = True
    
    def setup_hardware(self):
        if PI_AVAILABLE:
            try:
                self.camera = Picamera2()
                # CREATE ROI (Region of Interest)
                # This acts as a digital zoom. (x, y, width, height)
                # Values are normalized 0.0 to 1.0. 
                # This crops to the center 40% of the sensor where the prism is.
                config = self.camera.create_preview_configuration(
                    main={"size": CAMERA_CONFIG['resolution']}
                )
                
                # Apply the crop (Digital Zoom)
                # Format: (left, top, width, height)
                # 0.3, 0.3, 0.4, 0.4 crops to the center 40%
                self.camera.configure(config)
                self.camera.set_controls({"ScalerCrop": (0.3, 0.3, 0.4, 0.4)})
                
                self.camera.start()
                
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(self.led_pin, GPIO.OUT)
                GPIO.output(self.led_pin, GPIO.LOW)
                print("✅ Camera initialized with 2.5x Digital Zoom (ROI)")
            except Exception as e:
                print(f"❌ Camera fail: {e}")
                self.camera = None
        else:
            try:
                self.camera = cv2.VideoCapture(0)
            except: self.camera = None
    
    def get_frame(self):
        if not self.camera: return None
        with self._lock:
            try:
                if PI_AVAILABLE:
                    image_array = self.camera.capture_array()
                    return cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
                else:
                    ret, frame = self.camera.read()
                    return frame if ret else None
            except: return None

    def capture_image(self, save_path=None):
        if not self.camera: return None
        with self._lock:
            try:
                GPIO.output(self.led_pin, GPIO.HIGH) if PI_AVAILABLE else None
                time.sleep(0.3)
                
                if PI_AVAILABLE:
                    image_array = self.camera.capture_array()
                    image = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
                else:
                    ret, image = self.camera.read(); image = image if ret else None
                
                GPIO.output(self.led_pin, GPIO.LOW) if PI_AVAILABLE else None
                
                processed = self.preprocess_image(image)
                if save_path and processed is not None:
                    cv2.imwrite(str(save_path), processed)
                return processed
            except Exception as e:
                print(f"❌ Capture fail: {e}")
                return None
    
    def preprocess_image(self, image):
        if image is None: return None
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        
        # 1. CLAHE for ridge enhancement
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        
        # 2. Adaptive Thresholding (Crucial for DIY sensors)
        # Standard thresholding fails if lighting is uneven
        binary = cv2.adaptiveThreshold(
            enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # 3. Morphological Cleaning
        kernel = np.ones((2,2), np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
        
        return cv2.resize(cleaned, IMAGE_CONFIG['processing_size'])
    
    def cleanup(self):
        with self._lock:
            if PI_AVAILABLE and self.camera:
                self.camera.stop(); self.camera.close(); GPIO.cleanup()
            elif self.camera: self.camera.release()
            FingerprintCapture._instance = None
