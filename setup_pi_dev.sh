#!/bin/bash

# Raspberry Pi Development Environment Setup Script
# Run this script on your Raspberry Pi after fresh Ubuntu installation

echo "🔧 Setting up Raspberry Pi for Fingerprint Access Control System..."

# Update system
echo "📦 Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install essential development tools
echo "🛠️ Installing development tools..."
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    vim \
    htop \
    curl \
    wget \
    build-essential \
    cmake \
    pkg-config

# Install OpenCV dependencies
echo "📷 Installing OpenCV dependencies..."
sudo apt install -y \
    libopencv-dev \
    python3-opencv \
    libatlas-base-dev \
    libjasper-dev \
    libhdf5-dev \
    libhdf5-serial-dev \
    libqtcore4 \
    libqtgui4 \
    libqtwebkit4 \
    libqt4-test

# Install camera and GPIO libraries
echo "📸 Installing camera and GPIO libraries..."
sudo apt install -y \
    python3-picamera2 \
    python3-libcamera \
    python3-rpi.gpio \
    libcamera-apps \
    python3-pyqt5 \
    python3-pyqt5.qtwidgets

# Enable SSH (if not already enabled)
echo "🔐 Enabling SSH..."
sudo systemctl enable ssh
sudo systemctl start ssh

# Enable camera interface
echo "📷 Enabling camera interface..."
sudo raspi-config nonint do_camera 0

# Add user to required groups
echo "👤 Adding user to GPIO and video groups..."
sudo usermod -a -G gpio $USER
sudo usermod -a -G video $USER

# Create project directory
echo "📁 Creating project directory..."
mkdir -p /home/$USER/fingerprint_system
cd /home/$USER/fingerprint_system

# Create Python virtual environment
echo "🐍 Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python packages
echo "📚 Installing Python packages..."
pip install --upgrade pip
pip install \
    opencv-python \
    numpy \
    scikit-image \
    scikit-learn \
    fpdf2 \
    psutil \
    RPi.GPIO \
    picamera2 \
    pillow \
    PyQt5 \
    matplotlib

# Create project structure
echo "🏗️ Creating project structure..."
mkdir -p {data/fingerprints,data/admin,data/logs,reports,assets}

# Set permissions for GPIO
echo "🔧 Setting GPIO permissions..."
sudo chmod 666 /dev/gpiomem

echo "✅ Setup complete! You can now SSH into this Pi from your laptop."
echo "🌐 Network Information:"
hostname -I
echo "💡 Next steps:"
echo "   1. Note the IP address above"
echo "   2. From your laptop: ssh $USER@<PI_IP_ADDRESS>"
echo "   3. Activate virtual environment: source ~/fingerprint_system/venv/bin/activate"
echo "   4. Reboot to apply group changes: sudo reboot"