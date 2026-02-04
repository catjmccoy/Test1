#!/bin/bash
# =============================================================
#  Pokedex Installer for Raspberry Pi
#  Run:  chmod +x install.sh && ./install.sh
# =============================================================

set -e

echo "========================================"
echo "  POKEDEX INSTALLER"
echo "========================================"
echo ""

# ---- System packages ----
echo "[1/4] Installing system packages..."
sudo apt-get update -qq
sudo apt-get install -y -qq \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    fonts-dejavu \
    libopenjp2-7 \
    libtiff5

# ---- Enable SPI (needed for display) ----
echo "[2/4] Enabling SPI interface..."
if ! grep -q "^dtparam=spi=on" /boot/config.txt 2>/dev/null; then
    echo "dtparam=spi=on" | sudo tee -a /boot/config.txt > /dev/null
    echo "  SPI enabled (reboot required for first use)"
else
    echo "  SPI already enabled"
fi

# ---- Python virtual environment ----
echo "[3/4] Setting up Python environment..."
VENV_DIR="$(dirname "$0")/venv"
python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

pip install --upgrade pip -q
pip install Pillow -q
pip install st7735 -q
pip install RPi.GPIO -q
pip install spidev -q

echo "[4/4] Installation complete!"
echo ""
echo "========================================"
echo "  USAGE"
echo "========================================"
echo ""
echo "  Activate venv:   source venv/bin/activate"
echo "  Run on Pi:       python3 main.py"
echo ""
echo "  For desktop testing (pygame emulator):"
echo "    pip install pygame"
echo "    python3 main.py --emulator"
echo ""
echo "  Place custom sprites in data/sprites/"
echo "  as 001.png, 002.png, etc. (32x32 recommended)"
echo ""
echo "========================================"
