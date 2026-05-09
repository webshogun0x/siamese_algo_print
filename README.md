# Fingerprint Access Control System - Development Setup

A standalone fingerprint access control system for Raspberry Pi 4B with touchscreen GUI, camera-based fingerprint capture, and servo motor control.

## 🎯 System Overview

**Hardware**: Raspberry Pi 4B + CSI Camera + 7" Touchscreen + SG90 Servo + Glass Prism + LED
**Users**: Up to 250 users with naming convention `firstname_lastname_id`
**Admin**: Single admin with fingerprint authentication
**Storage**: File-based (no database required)
**Network**: Standalone system (no internet required)

## 🚀 Quick Setup Commands

### 📱 On Raspberry Pi (Ubuntu OS)

```bash
# 1. Update system
sudo apt update && sudo apt upgrade -y

# 2. Make setup script executable and run
chmod +x setup_pi_dev.sh
./setup_pi_dev.sh

# 3. Enable camera and GPIO
sudo raspi-config
# Navigate to: Interface Options > Camera > Enable
# Navigate to: Interface Options > SSH > Enable
# Reboot when prompted

# 4. Test camera
libcamera-hello --display 0

# 5. Note your Pi's IP address
hostname -I
```

### 💻 On Your Laptop

```bash
# 1. Setup development environment
chmod +x setup_laptop_dev.sh
./setup_laptop_dev.sh

# 2. Generate SSH key (if you don't have one)
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# 3. Copy SSH key to Pi (replace with your Pi's IP)
ssh-copy-id pi@192.168.1.100

# 4. Update SSH config
nano ~/.ssh/config

# Add this configuration:
Host raspberry-pi
    HostName 192.168.1.100  # Replace with your Pi's IP
    User pi                 # Replace with your Pi username
    Port 22
    IdentityFile ~/.ssh/id_rsa
    ServerAliveInterval 60
    ServerAliveCountMax 3

# 5. Test SSH connection
ssh raspberry-pi
```

## 💻 Development Workflow

### Daily Development Process

```bash
# On your laptop:

# 1. Edit code in your preferred IDE
code raspberrypi_dev/

# 2. Sync changes to Pi
./sync_to_pi.sh

# 3. Connect to Pi for testing
./connect_to_pi.sh

# 4. On Pi, run the application
cd ~/fingerprint_system
source venv/bin/activate
python main.py
```

### VS Code Remote Development (Recommended)

```bash
# 1. Install VS Code Remote SSH extension
code --install-extension ms-vscode-remote.remote-ssh

# 2. Connect to Pi via VS Code
# Press Ctrl+Shift+P, type "Remote-SSH: Connect to Host"
# Select "raspberry-pi"

# 3. Open project folder on Pi
# File > Open Folder > /home/pi/fingerprint_system
```

## 📁 Project Structure

```
raspberrypi_dev/
├── main.py                    # Main GUI application
├── fingerprint_capture.py     # Camera and image processing
├── fingerprint_matcher.py     # Matching logic (extends siamese_fingerprint_match.py)
├── servo_controller.py        # SG90 servo motor control
├── admin_manager.py          # Admin authentication
├── report_generator.py       # PDF report generation
├── config.py                 # System configuration
├── requirements.txt          # Python dependencies
├── setup_pi_dev.sh          # Pi setup script
├── setup_laptop_dev.sh      # Laptop setup script
├── sync_to_pi.sh            # File sync script
├── connect_to_pi.sh         # Quick SSH script
├── data/
│   ├── fingerprints/        # User fingerprints (firstname_lastname_id_finger.jpg)
│   ├── admin/               # Admin fingerprint
│   └── logs/               # Access logs
├── reports/                # Generated PDF reports
└── assets/                # GUI assets and logo
```

## 🔧 Hardware Connections

### GPIO Pin Assignments
```
SG90 Servo Motor:
- VCC (Red)    → 5V (Pin 2)
- GND (Brown)  → GND (Pin 6)
- Signal (Orange) → GPIO 18 (Pin 12)

LED Lighting:
- Anode (+)    → GPIO 24 (Pin 18)
- Cathode (-)  → GND (Pin 20)

CSI Camera:
- Connect to CSI port on Pi

7" Touchscreen:
- Connect via DSI port or HDMI + USB for touch
```

## 🖥️ System Features

### User Interface Flow
```
Main Screen → "Scan Fingerprint" Button
    ↓
Camera Capture → Image Processing → Matching
    ↓
Access Granted: Servo rotates → Wait 5s → Return
Access Denied: Show error message

Admin Access:
Settings Button → Admin Fingerprint Scan → Admin Panel
    ├── Register New User
    ├── Export Reports
    └── Clear Logs
```

### File Naming Convention
```
User Fingerprints:
- john_doe_001_thumb.jpg
- jane_smith_002_index.jpg
- mike_wilson_003_middle.jpg

Admin Fingerprint:
- admin_001_thumb.jpg

Access Logs:
- access_log_2024_01_15.txt

Reports:
- fingerprint_report_2024_01_15.pdf
```

## 🔍 Testing Commands

### On Raspberry Pi

```bash
# Test camera
python -c "from picamera2 import Picamera2; cam = Picamera2(); cam.start(); print('Camera OK')"

# Test GPIO (servo)
python -c "import RPi.GPIO as GPIO; GPIO.setmode(GPIO.BCM); print('GPIO OK')"

# Test image processing
python -c "import cv2; print('OpenCV version:', cv2.__version__)"

# Test fingerprint matching
cd ~/fingerprint_system
python siamese_fingerprint_match.py

# Run main application
python main.py
```

### Development Testing

```bash
# Sync and test cycle
./sync_to_pi.sh && ./connect_to_pi.sh

# On Pi terminal:
cd ~/fingerprint_system
source venv/bin/activate
python main.py
```

## 🛠️ Troubleshooting

### Common Issues

**Camera not working:**
```bash
# Check camera detection
vcgencmd get_camera

# Enable camera interface
sudo raspi-config
# Interface Options > Camera > Enable
```

**SSH connection issues:**
```bash
# Check Pi's IP address
hostname -I

# Test SSH connection
ssh -v pi@192.168.1.100

# Regenerate SSH keys if needed
ssh-keygen -R 192.168.1.100
```

**Permission issues:**
```bash
# Fix GPIO permissions
sudo usermod -a -G gpio $USER
sudo usermod -a -G video $USER

# Logout and login again
```

**Python dependencies:**
```bash
# Reinstall requirements
cd ~/fingerprint_system
source venv/bin/activate
pip install -r requirements.txt
```

## 📊 Performance Specifications

- **Fingerprint Matching**: ~4ms per comparison (from siamese_fingerprint_match.py)
- **Image Processing**: Real-time capture and B&W conversion
- **Servo Response**: <1 second activation
- **User Capacity**: 250 users maximum
- **Storage**: File-based, no database overhead
- **Memory Usage**: <5MB during processing

## 🔐 Security Features

- Admin fingerprint authentication for settings access
- All access attempts logged with timestamp
- Fingerprint templates stored as processed images
- No network connectivity required (air-gapped system)
- Secure file-based storage

## 📋 Development Phases

### Phase 1: Basic Setup ✅
- [x] Development environment
- [x] SSH remote access
- [x] Project structure

### Phase 2: Hardware Integration
- [ ] Camera capture module
- [ ] Servo motor control
- [ ] GPIO LED control
- [ ] Touchscreen GUI

### Phase 3: Core Functionality
- [ ] Fingerprint registration
- [ ] Image processing pipeline
- [ ] Matching algorithm integration
- [ ] Access control logic

### Phase 4: Admin Features
- [ ] Admin authentication
- [ ] User management
- [ ] Report generation
- [ ] Log management

### Phase 5: Testing & Optimization
- [ ] Hardware testing
- [ ] Performance optimization
- [ ] Error handling
- [ ] User experience refinement

## 📞 Support

For development issues:
1. Check the troubleshooting section
2. Verify hardware connections
3. Test individual components
4. Check system logs: `tail -f ~/fingerprint_system/data/logs/system.log`

---

**Ready to start development!** Run the setup scripts and begin coding on your laptop while testing on the Pi.