# VDL2 Monitor for Raspberry Pi

Monitor VDL Mode 2 aviation datalink messages using an RTL-SDR on a Raspberry Pi. Captures messages from aircraft and ground stations on frequencies 136.725, 136.775, 136.875, and 136.975 MHz.

## Hardware Requirements

- Raspberry Pi (tested on Pi Zero 2W)
- RTL-SDR dongle (tested with RTL-SDR Blog V4)
- Antenna tuned for ~136 MHz (VHF airband)

## Quick Setup

```bash
git clone https://github.com/YOUR_USERNAME/vdl2-pi-monitor.git
cd vdl2-pi-monitor
chmod +x setup.sh
./setup.sh
```

## Manual Installation

### 1. Install Dependencies

```bash
sudo apt-get update
sudo apt-get install -y rtl-sdr librtlsdr-dev git cmake build-essential \
    libglib2.0-dev libconfig-dev libfftw3-dev libxml2-dev zlib1g-dev python3
```

### 2. Build libacars

```bash
cd ~
git clone https://github.com/szpajder/libacars.git
cd libacars && mkdir build && cd build
cmake .. && make -j$(nproc)
sudo make install && sudo ldconfig
```

### 3. Build dumpvdl2

```bash
cd ~
git clone https://github.com/szpajder/dumpvdl2.git
cd dumpvdl2 && mkdir build && cd build
cmake .. && make -j$(nproc)
sudo make install
```

### 4. Setup RTL-SDR Permissions

```bash
echo 'SUBSYSTEM=="usb", ATTRS{idVendor}=="0bda", ATTRS{idProduct}=="2838", MODE="0666"' | \
    sudo tee /etc/udev/rules.d/20-rtlsdr.rules
sudo udevadm control --reload-rules
sudo udevadm trigger
```

### 5. Install Monitor Scripts

```bash
mkdir -p ~/vdl2-monitor
cp monitor.sh analyze.py ~/vdl2-monitor/
chmod +x ~/vdl2-monitor/*.sh ~/vdl2-monitor/*.py
```

### 6. Setup Systemd Service

```bash
sudo cp vdl2-monitor.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable vdl2-monitor
sudo systemctl start vdl2-monitor
```

## Usage

### Start/Stop Monitoring

```bash
sudo systemctl start vdl2-monitor
sudo systemctl stop vdl2-monitor
sudo systemctl status vdl2-monitor
```

### View Live Logs

```bash
journalctl -u vdl2-monitor -f
```

### Analyze Captured Data

```bash
python3 ~/vdl2-monitor/analyze.py
```

### Check Message Count

```bash
wc -l ~/vdl2-data/vdl2_*.json
```

## Data Output

Messages are saved to `~/vdl2-data/vdl2_YYYYMMDD.json` in JSON Lines format.

Each line is a JSON object containing:
- Timestamp
- Frequency
- Signal level
- Message type (ACARS, XID, etc.)
- Source/destination addresses
- Message content

## Configuration

Environment variables in the systemd service:
- `VDL2_DATA_DIR` - Output directory (default: ~/vdl2-data)
- `VDL2_GAIN` - RTL-SDR gain in dB (default: 49.6)

## Ground Station Reception

For best ground station reception:
- Elevate the antenna (roof mount ideal)
- Use line-of-sight to target airports
- A half-wave dipole (~55cm per element for 136 MHz) works well

Ground stations transmit upward to aircraft, so reception from ground level can be challenging.

## Monitored Frequencies

| Frequency | Usage |
|-----------|-------|
| 136.725 MHz | VDL2 data |
| 136.775 MHz | VDL2 data |
| 136.875 MHz | VDL2 data |
| 136.975 MHz | VDL2 signaling/data |

## License

MIT
