#!/bin/bash
# Setup script for pre-commit hooks on host machine

set -e

echo "Setting up pre-commit hooks..."

# Check if Python is installed
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "Error: Python is not installed on your system."
    echo "Please install Python 3.8+ from https://www.python.org/downloads/"
    exit 1
fi

# Use python3 or python
PYTHON_CMD="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_CMD="python"
fi

echo "Using Python: $($PYTHON_CMD --version)"

# Install pre-commit if not already installed
if ! command -v pre-commit &> /dev/null; then
    echo "Installing pre-commit..."
    $PYTHON_CMD -m pip install --user pre-commit
else
    echo "pre-commit is already installed: $(pre-commit --version)"
fi

# Install the git hooks
echo "Installing git hooks..."
pre-commit install

echo ""
echo "✓ Pre-commit hooks installed successfully!"
echo ""
echo "The hooks will now run automatically when you commit."
echo "To run manually: pre-commit run --all-files"
