@echo off
REM Setup script for pre-commit hooks on Windows host machine

echo Setting up pre-commit hooks...

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed on your system.
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    exit /b 1
)

echo Using Python:
python --version

REM Install pre-commit if not already installed
pre-commit --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing pre-commit...
    python -m pip install --user pre-commit
) else (
    echo pre-commit is already installed
    pre-commit --version
)

REM Install the git hooks
echo Installing git hooks...
pre-commit install

echo.
echo ✓ Pre-commit hooks installed successfully!
echo.
echo The hooks will now run automatically when you commit.
echo To run manually: pre-commit run --all-files
