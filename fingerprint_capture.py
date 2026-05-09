"""
Fingerprint Capture Module
Handles camera control, image capture, and preprocessing.
Implements Singleton pattern for resource management.
"""

import cv2
import numpy as np
import time
import threading
from pathlib import Path
from datetime import datetime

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
        if self._initialized:
            return
            
        self.camera = None
        self.led_pin = GPIO_CONFIG['led_pin']
        self.setup_hardware()
        self._initialized = True
    
    def setup_hardware(self):
        """Initialize camera and LED"""
        if PI_AVAILABLE:
            # Setup GPIO for LED
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(self.led_pin, GPIO.OUT)
            GPIO.output(self.led_pin, GPIO.LOW)
            
            # Setup camera
            try:
                self.camera = Picamera2()
                # Use a configuration that supports both video and still for speed
                config = self.camera.create_preview_configuration(
                    main={"size": CAMERA_CONFIG['resolution']}
                )
                self.camera.configure(config)
                self.camera.start()
                print("✅ Camera initialized and started successfully")
            except Exception as e:
                print(f"❌ Camera initialization failed: {e}")
                self.camera = None
        else:
            print("🔧 Development mode - using webcam fallback")
            try:
                self.camera = cv2.VideoCapture(0)
                if not self.camera.isOpened():
                    print("❌ Webcam fallback failed")
                    self.camera = None
            except Exception as e:
                print(f"❌ Webcam initialization failed: {e}")
                self.camera = None
    
    def get_frame(self):
        """Get a raw frame for live preview without LED or processing"""
        if not self.camera:
            return None
            
        with self._lock:
            try:
                if PI_AVAILABLE:
                    # Picamera2 capture_array is fast when already started
                    image_array = self.camera.capture_array()
                    if len(image_array.shape) == 3:
                        return cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
                    return image_array
                else:
                    ret, frame = self.camera.read()
                    return frame if ret else None
            except:
                return None

    def turn_on_led(self):
        """Turn on LED for fingerprint illumination"""
        if PI_AVAILABLE:
            GPIO.output(self.led_pin, GPIO.HIGH)
    
    def turn_off_led(self):
        """Turn off LED"""
        if PI_AVAILABLE:
            GPIO.output(self.led_pin, GPIO.LOW)
    
    def capture_image(self, save_path=None):
        """
        Capture fingerprint image with LED illumination and full preprocessing
        """
        if not self.camera:
            return None
        
        with self._lock:
            try:
                self.turn_on_led()
                time.sleep(0.3)  # Allow LED to stabilize and camera to adjust
                
                if PI_AVAILABLE:
                    image_array = self.camera.capture_array()
                    if len(image_array.shape) == 3:
                        image = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
                    else:
                        image = image_array
                else:
                    ret, image = self.camera.read()
                    if not ret: return None
                
                self.turn_off_led()
                
                # Process the image
                processed_image = self.preprocess_image(image)
                
                if save_path:
                    cv2.imwrite(str(save_path), processed_image)
                
                return processed_image
            except Exception as e:
                print(f"❌ Capture failed: {e}")
                self.turn_off_led()
                return None
    
    def preprocess_image(self, image):
        if image is None: return None
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        resized = cv2.resize(gray, IMAGE_CONFIG['processing_size'])
        blurred = cv2.GaussianBlur(resized, IMAGE_CONFIG['gaussian_blur_kernel'], 0)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(blurred)
        _, binary = cv2.threshold(enhanced, IMAGE_CONFIG['threshold_binary'], 255, cv2.THRESH_BINARY)
        kernel = np.ones(IMAGE_CONFIG['morphology_kernel_size'], np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel)
        return cleaned
    
    def cleanup(self):
        with self._lock:
            if PI_AVAILABLE:
                self.turn_off_led()
                if self.camera:
                    try:
                        self.camera.stop()
                        self.camera.close()
                    except: pass
                GPIO.cleanup()
            elif self.camera:
                self.camera.release()
            
            self.camera = None
            self._initialized = False
            FingerprintCapture._instance = None
