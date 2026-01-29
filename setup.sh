#!/bin/bash
# Quick Setup Script for NMT Unit Generator

echo "=================================================="
echo "  NMT Unit Generator - Quick Setup"
echo "=================================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✓ Python $PYTHON_VERSION found"

# Check pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip not found. Please install pip"
    exit 1
fi

echo "✓ pip found"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""

# Create necessary directories
echo "Creating directories..."
mkdir -p data
mkdir -p generated_units
mkdir -p test_output
echo "✓ Directories created"

echo ""
echo "=================================================="
echo "  Setup Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Run tests:"
echo "   python3 test_backend.py"
echo ""
echo "2. Start the backend API:"
echo "   cd python_backend && python3 app.py"
echo ""
echo "3. Test API endpoints:"
echo "   curl http://localhost:5000/api/health"
echo ""
echo "4. Generate a test unit:"
echo "   See README.md for examples"
echo ""
echo "=================================================="
