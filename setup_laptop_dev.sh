#!/bin/bash

# Laptop Development Environment Setup for Raspberry Pi Remote Development
# Run this script on your laptop

echo "💻 Setting up laptop for Raspberry Pi remote development..."

# Install VS Code extensions for remote development (if VS Code is installed)
if command -v code &> /dev/null; then
    echo "📝 Installing VS Code extensions..."
    code --install-extension ms-vscode-remote.remote-ssh
    code --install-extension ms-python.python
    code --install-extension ms-python.pylint
    code --install-extension ms-toolsai.jupyter
    echo "✅ VS Code extensions installed"
else
    echo "⚠️ VS Code not found. Install it for better remote development experience."
fi

# Create SSH config template
echo "🔐 Creating SSH config template..."
mkdir -p ~/.ssh

cat > ~/.ssh/config_pi_template << 'EOF'
# Add this to your ~/.ssh/config file
Host raspberry-pi
    HostName <PI_IP_ADDRESS>
    User <PI_USERNAME>
    Port 22
    IdentityFile ~/.ssh/id_rsa
    ServerAliveInterval 60
    ServerAliveCountMax 3
EOF

echo "📋 SSH config template created at ~/.ssh/config_pi_template"

# Create development sync script
cat > sync_to_pi.sh << 'EOF'
#!/bin/bash

# Sync local development files to Raspberry Pi
# Usage: ./sync_to_pi.sh

PI_HOST="raspberry-pi"  # Change this to your Pi's hostname or IP
PI_PATH="/home/pi/fingerprint_system/"
LOCAL_PATH="./raspberrypi_dev/"

echo "🔄 Syncing files to Raspberry Pi..."

# Sync files (excluding virtual environment and cache files)
rsync -avz --exclude='venv/' --exclude='__pycache__/' --exclude='*.pyc' \
    $LOCAL_PATH $PI_HOST:$PI_PATH

echo "✅ Sync complete!"
EOF

chmod +x sync_to_pi.sh

# Create remote development helper script
cat > connect_to_pi.sh << 'EOF'
#!/bin/bash

# Quick connect to Raspberry Pi and activate project environment
# Usage: ./connect_to_pi.sh

PI_HOST="raspberry-pi"  # Change this to your Pi's hostname or IP

echo "🔌 Connecting to Raspberry Pi..."
ssh -t $PI_HOST "cd ~/fingerprint_system && source venv/bin/activate && bash"
EOF

chmod +x connect_to_pi.sh

echo "✅ Laptop setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Update ~/.ssh/config with your Pi's IP address using the template"
echo "2. Generate SSH key: ssh-keygen -t rsa -b 4096"
echo "3. Copy key to Pi: ssh-copy-id pi@<PI_IP_ADDRESS>"
echo "4. Test connection: ssh raspberry-pi"
echo "5. Use ./sync_to_pi.sh to sync your code"
echo "6. Use ./connect_to_pi.sh for quick SSH access"