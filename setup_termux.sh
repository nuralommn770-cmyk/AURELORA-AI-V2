#!/data/data/com.termux/files/usr/bin/bash
# AURELORA AI — Termux Environment Setup & Verification Script
# Target: Android 12, ARM64 / aarch64, ~4 GB RAM, No Root Required

set -e

echo "============================================"
echo "   AURELORA AI v1.0 — Termux Setup Check"
echo "============================================"

echo "[1/5] Checking system architecture..."
uname -m || true

echo "[2/5] Checking Python 3..."
if command -v python3 >/dev/null 2>&1; then
    python3 --version
else
    echo "Python 3 not found. Installing via pkg..."
    pkg update -y && pkg install -y python
fi

echo "[3/5] Checking RAM and storage..."
free -h || cat /proc/meminfo | head -n 3 || true
df -h . || true

echo "[4/5] Ensuring project directories exist..."
mkdir -p logs storage/conversations storage/memory storage/knowledge \
         models/vocabulary models/intent models/experimental

echo "[5/5] Running AURELORA AI self-test suite..."
python3 -m unittest discover -s tests -v

echo ""
echo "Setup complete! Start AURELORA AI with:"
echo "  python3 main.py"
echo ""
echo "Optional: For Termux voice support later, install Termux:API app and run:"
echo "  pkg install termux-api"
