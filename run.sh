#!/usr/bin/env bash
set -e

echo "========================================================"
echo "     AI MAZE WARS - THE INTELLIGENT ARENA (Launcher)"
echo "========================================================"

if command -v python3 &>/dev/null; then
    PYTHON_CMD=python3
elif command -v python &>/dev/null; then
    PYTHON_CMD=python
else
    echo "[ERROR] Python 3 is not installed. Please install Python 3.10+."
    exit 1
fi

echo "[INFO] Using $($PYTHON_CMD --version)"

if [ ! -d "venv" ]; then
    echo "[INFO] Creating virtual environment..."
    $PYTHON_CMD -m venv venv || echo "[WARNING] venv creation failed, continuing with system python."
fi

if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    PYTHON_CMD=python
fi

echo "[INFO] Installing dependencies..."
$PYTHON_CMD -m pip install -r requirements.txt

echo "[INFO] Starting AI Maze Wars..."
$PYTHON_CMD main.py
