#!/usr/bin/env bash
set -e

# ==============================================================================
# Production Financial Document Pipeline Launcher (Linux / Mac / Server)
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================================="
echo " Starting Financial Document Pipeline on High-Spec Machine"
echo " Working Directory: $SCRIPT_DIR"
echo "=========================================================="

# 1. Activate Virtual Environment if exists
if [ -d ".venv" ]; then
    echo "[+] Activating virtual environment (.venv)..."
    source .venv/bin/activate
elif [ -d "venv" ]; then
    echo "[+] Activating virtual environment (venv)..."
    source venv/bin/activate
fi

# 2. Check for .env file
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
    echo "[!] No .env found. Copying .env.example -> .env..."
    cp .env.example .env
    echo "[!] Please verify or set your GEMINI_API_KEY in .env if running OCR on scans."
fi

# 3. Detect available CPU cores for optimal worker threading
CORES=$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)
WORKERS=$(( CORES > 16 ? 16 : CORES ))
echo "[+] Detected $CORES CPU cores. Using $WORKERS worker threads."

# 4. Run the pipeline passing any command line arguments
python3 run_pipeline.py --workers "$WORKERS" "$@"
