"""
Servo Controller Module
Handles GPIO control for the door lock servo motor.
"""

import time
import threading

try:
    import RPi.GPIO as GPIO
    PI_AVAILABLE = True
except ImportError:
    PI_AVAILABLE = False

from config import GPIO_CONFIG

class ServoController:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(ServoController, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
            
        self.pin = GPIO_CONFIG['servo_pin']
        self.freq = GPIO_CONFIG['servo_frequency']
        self.pwm = None
        self.setup_hardware()
        self._initialized = True

    def setup_hardware(self):
        if PI_AVAILABLE:
            try:
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(self.pin, GPIO.OUT)
                self.pwm = GPIO.PWM(self.pin, self.freq)
                self.pwm.start(0)
                print(f"✅ Servo initialized on GPIO {self.pin}")
            except Exception as e:
                print(f"❌ Servo initialization failed: {e}")
                self.pwm = None
        else:
            print("🔧 Development mode - Servo controller using software simulation")

    def angle_to_duty_cycle(self, angle):
        """Convert angle (0-180) to duty cycle (2-12)"""
        return 2 + (angle / 18)

    def set_angle(self, angle):
        """Set servo to specific angle"""
        if PI_AVAILABLE and self.pwm:
            duty = self.angle_to_duty_cycle(angle)
            self.pwm.ChangeDutyCycle(duty)
            time.sleep(0.5) # Allow movement
            self.pwm.ChangeDutyCycle(0) # Stop sending signal to prevent jitter
            print(f"🔓 Servo set to {angle}°")
        else:
            print(f"🔓 [SIMULATION] Servo set to {angle}°")

    def unlock_door(self):
        """Unlock door for a specified time then lock back"""
        print("🚪 Unlocking door...")
        self.set_angle(GPIO_CONFIG['servo_angle_open'])
        
        # We use a thread for the wait/relock if we don't want to block, 
        # but usually the worker thread handles this.
        # For simplicity and safety, we provide a blocking version here
        # which can be called from a worker thread.
        time.sleep(GPIO_CONFIG['servo_hold_time'])
        self.lock_door()

    def lock_door(self):
        """Lock the door"""
        print("🔒 Locking door...")
        self.set_angle(GPIO_CONFIG['servo_angle_closed'])

    def cleanup(self):
        with self._lock:
            if PI_AVAILABLE and self.pwm:
                self.pwm.stop()
            self.pwm = None
            self._initialized = False
            ServoController._instance = None
            print("🧹 Servo resources cleaned up")
