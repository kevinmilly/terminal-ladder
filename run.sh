#!/bin/bash

# Terminal Ladder Bootstrap for Unix
VENV_DIR=".venv"

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "Python 3 not found! Please install Python 3.12 or newer."
    exit 1
fi

# Check if .venv exists
if [ ! -d "$VENV_DIR" ]; then
    echo "First time setup: Creating virtual environment and installing dependencies..."
    python3 -m venv "$VENV_DIR"
    "$VENV_DIR/bin/pip" install --upgrade pip
    "$VENV_DIR/bin/pip" install -e .
fi

# Run the app
echo "Launching Terminal Ladder..."
"./$VENV_DIR/bin/terminal-ladder" "$@"
