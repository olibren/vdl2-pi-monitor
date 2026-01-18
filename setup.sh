#!/bin/bash
# VDL2 Monitor Setup Script for Raspberry Pi
# Installs dumpvdl2 and sets up continuous monitoring

set -e

echo "=== VDL2 Monitor Setup for Raspberry Pi ==="
echo ""

# Check if running on Pi
if [[ ! -f /etc/rpi-issue ]]; then
    echo "Warning: This doesn't appear to be a Raspberry Pi"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    [[ ! $REPLY =~ ^[Yy]$ ]] && exit 1
fi

# Update system
echo "[1/6] Updating system packages..."
sudo apt-get update

# Install build dependencies
echo "[2/6] Installing build dependencies..."
sudo apt-get install -y \
    rtl-sdr librtlsdr-dev \
    git cmake build-essential \
    libglib2.0-dev libconfig-dev \
    libfftw3-dev libxml2-dev zlib1g-dev \
    python3

# Build libacars
echo "[3/6] Building libacars..."
if [[ ! -d ~/libacars ]]; then
    cd ~
    git clone https://github.com/szpajder/libacars.git
    cd libacars
    mkdir -p build && cd build
    cmake ..
    make -j$(nproc)
    sudo make install
    sudo ldconfig
else
    echo "  libacars already exists, skipping..."
fi

# Build dumpvdl2
echo "[4/6] Building dumpvdl2..."
if [[ ! -d ~/dumpvdl2 ]]; then
    cd ~
    git clone https://github.com/szpajder/dumpvdl2.git
    cd dumpvdl2
    mkdir -p build && cd build
    cmake ..
    make -j$(nproc)
    sudo make install
else
    echo "  dumpvdl2 already exists, skipping..."
fi

# Verify installation
echo "[5/6] Verifying installation..."
dumpvdl2 --version

# Setup RTL-SDR permissions
echo "[6/6] Setting up RTL-SDR permissions..."
sudo tee /etc/udev/rules.d/20-rtlsdr.rules > /dev/null << 'EOF'
SUBSYSTEM=="usb", ATTRS{idVendor}=="0bda", ATTRS{idProduct}=="2838", MODE="0666"
EOF
sudo udevadm control --reload-rules
sudo udevadm trigger

# Setup monitor directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p ~/vdl2-monitor
cp "$SCRIPT_DIR/monitor.sh" ~/vdl2-monitor/
cp "$SCRIPT_DIR/analyze.py" ~/vdl2-monitor/
chmod +x ~/vdl2-monitor/monitor.sh
chmod +x ~/vdl2-monitor/analyze.py

# Install systemd service
sudo cp "$SCRIPT_DIR/vdl2-monitor.service" /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable vdl2-monitor

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start monitoring:"
echo "  sudo systemctl start vdl2-monitor"
echo ""
echo "To check status:"
echo "  sudo systemctl status vdl2-monitor"
echo ""
echo "To view logs:"
echo "  journalctl -u vdl2-monitor -f"
echo ""
echo "To analyze captured data:"
echo "  python3 ~/vdl2-monitor/analyze.py"
echo ""
echo "Data is stored in: ~/vdl2-data/"
