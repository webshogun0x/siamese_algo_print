"""
Fingerprint Access Control System Configuration
"""

import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
FINGERPRINT_DIR = DATA_DIR / "fingerprints"
ADMIN_DIR = DATA_DIR / "admin"
LOGS_DIR = DATA_DIR / "logs"
REPORTS_DIR = BASE_DIR / "reports"
ASSETS_DIR = BASE_DIR / "assets"

# Ensure directories exist
for directory in [DATA_DIR, FINGERPRINT_DIR, ADMIN_DIR, LOGS_DIR, REPORTS_DIR, ASSETS_DIR]:
    directory.mkdir(exist_ok=True)

# Camera settings
CAMERA_CONFIG = {
    'resolution': (640, 480),
    'framerate': 30,
    'rotation': 0,
    'brightness': 50,
    'contrast': 0,
    'saturation': 0,
    'sharpness': 0,
    'iso': 0,
    'exposure_mode': 'auto',
    'awb_mode': 'auto'
}

# Image processing settings
IMAGE_CONFIG = {
    'capture_formats': ['jpg', 'jpeg', 'bmp', 'png'],
    'processing_size': (256, 256),
    'threshold_binary': 127,
    'gaussian_blur_kernel': (5, 5),
    'morphology_kernel_size': (3, 3)
}

# Fingerprint matching settings
MATCHING_CONFIG = {
    'similarity_threshold': 70.0,
    'max_stored_fingerprints': 250,
    'match_timeout_seconds': 5.0
}

# Hardware GPIO pins
GPIO_CONFIG = {
    'servo_pin': 18,
    'led_pin': 24,
    'servo_frequency': 50,  # 50Hz for SG90
    'servo_angle_open': 90,  # Angle when access granted
    'servo_angle_closed': 0,  # Default position
    'servo_hold_time': 5  # Hold open for 5 seconds
}

# GUI settings
GUI_CONFIG = {
    'window_width': 800,
    'window_height': 480,
    'fullscreen': True,
    'font_size': 16,
    'button_height': 80,
    'button_width': 200
}

# File naming convention
NAMING_CONFIG = {
    'user_format': '{firstname}_{lastname}_{id}_{finger}.jpg',
    'admin_format': 'admin_{id}_{finger}.jpg',
    'log_format': 'access_log_{date}.txt',
    'report_format': 'fingerprint_report_{date}.pdf'
}

# Logging settings
LOGGING_CONFIG = {
    'log_file': LOGS_DIR / "system.log",
    'access_log_dir': LOGS_DIR,
    'log_level': 'INFO',
    'max_log_size_mb': 10,
    'backup_count': 5
}

# System limits
SYSTEM_LIMITS = {
    'max_users': 250,
    'max_fingerprints_per_user': 5,
    'max_failed_attempts': 3,
    'lockout_time_minutes': 5
}