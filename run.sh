#!/bin/bash
# Calendar Generator Launcher Script
# Sets up virtual environment and runs the application

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

VENV_DIR="$SCRIPT_DIR/venv"
PYTHON="$VENV_DIR/bin/python"
PIP="$VENV_DIR/bin/pip"

echo "=== Calendar Generator Launcher ==="
echo "Working directory: $SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
    
    echo "Upgrading pip..."
    "$PIP" install --upgrade pip
    
    echo "Installing dependencies..."
    "$PIP" install -r requirements.txt
else
    echo "Virtual environment found."
fi

# Check if Pillow is installed
if ! "$PYTHON" -c "import PIL" 2>/dev/null; then
    echo "Installing missing dependencies..."
    "$PIP" install -r requirements.txt
fi

# Run the application
echo "Starting Calendar Generator..."
echo "=================================="
exec "$PYTHON" -m calendar_app