#!/usr/bin/env bash
# ============================================================
# Jeremy OS - One-click setup and launch (macOS / Linux)
# Run with: ./start_jeremy_os.sh
# Safe to run again later - it just launches the app if already set up.
# ============================================================

set -e
cd "$(dirname "$0")"

echo ""
echo "==============================================="
echo "  Jeremy OS - Setup and Launch"
echo "==============================================="
echo ""

if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 was not found on this system."
    echo "Please install Python 3.12+ from https://www.python.org/downloads/"
    exit 1
fi

if [ ! -d ".venv" ]; then
    echo "[1/3] Creating virtual environment..."
    python3 -m venv .venv
else
    echo "[1/3] Virtual environment already exists, skipping creation."
fi

echo "[2/3] Installing / updating dependencies..."
source .venv/bin/activate
pip install --upgrade pip > /dev/null
pip install -r requirements.txt

echo "[3/3] Launching Jeremy OS..."
echo ""
python main.py
