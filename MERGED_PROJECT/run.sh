#!/bin/bash
# Team Chaos - Unified System Startup Script (macOS/Linux)

echo "============================================"
echo "  Team Chaos - Unified Attendance System"
echo "  Starting Server..."
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.9 or higher."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

echo ""
echo "============================================"
echo "  Starting Flask Application"
echo "============================================"
echo ""

# Run the application
python app.py
