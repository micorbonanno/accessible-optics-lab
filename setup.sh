#!/usr/bin/env bash
# Quick setup for the accessible-optics-lab on a Raspberry Pi
# Run:  chmod +x setup.sh && ./setup.sh

set -e

echo "── Accessible Optics Lab — Pi setup ──"

# 1. Enable I2C if not already on
if ! grep -q "^dtparam=i2c_arm=on" /boot/config.txt 2>/dev/null &&
   ! grep -q "^dtparam=i2c_arm=on" /boot/firmware/config.txt 2>/dev/null; then
    echo "Enabling I2C (requires reboot afterward)..."
    sudo raspi-config nonint do_i2c 0
    NEED_REBOOT=1
fi

# 2. Install Python dependencies
echo "Installing Python packages..."
pip install --break-system-packages -r requirements.txt

# 3. Verify sensor
echo ""
echo "Checking I2C bus for TSL2591 (address 0x29)..."
if command -v i2cdetect &>/dev/null; then
    sudo i2cdetect -y 1 | grep -q "29" && echo "✓ TSL2591 detected at 0x29" \
        || echo "✗ Sensor not found — check wiring and cable"
else
    echo "i2c-tools not installed; run: sudo apt install i2c-tools"
fi

echo ""
if [ "${NEED_REBOOT:-0}" = "1" ]; then
    echo "I2C was just enabled — reboot the Pi, then run:"
else
    echo "Ready. Run:"
fi
echo "  python light_to_tone.py"
