# TESS - Team Chaos Analytics Module
# Quick Start Script for Unix/Linux/Mac

#!/bin/bash

echo "===================================="
echo "TESS - Team Chaos Analytics Module"
echo "Person 5 - Quick Start Script"
echo "===================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python is not installed"
    echo ""
    echo "Please install Python from: https://www.python.org/downloads/"
    exit 1
fi

echo "[OK] Python is installed"
echo ""

# Navigate to backend directory
cd "$(dirname "$0")/backend"

echo "Checking for required packages..."
echo ""

# Check if Flask is installed
python3 -c "import flask" &> /dev/null
if [ $? -ne 0 ]; then
    echo "[INFO] Installing required packages..."
    echo "This may take a few minutes..."
    echo ""
    pip3 install flask flask-cors python-dotenv pandas numpy matplotlib seaborn scikit-learn
    echo ""
    echo "[OK] Packages installed successfully!"
    echo ""
else
    echo "[OK] Required packages are already installed"
    echo ""
fi

echo "===================================="
echo "What would you like to do?"
echo "===================================="
echo ""
echo "1. Generate Sample Data"
echo "2. Run Flask Server"
echo "3. Both (Generate Data + Run Server)"
echo "4. Exit"
echo ""

read -p "Enter your choice (1-4): " choice

case $choice in
    1)
        echo ""
        echo "Generating sample data..."
        python3 src/sample_data.py
        echo ""
        echo "Done! Check the generated JSON files."
        ;;
    2)
        echo ""
        echo "Starting Flask server..."
        echo ""
        echo "Analytics Dashboard will be available at:"
        echo "http://localhost:5000/analytics"
        echo ""
        python3 src/main.py
        ;;
    3)
        echo ""
        echo "Generating sample data..."
        python3 src/sample_data.py
        echo ""
        echo "Starting Flask server..."
        echo ""
        echo "Analytics Dashboard will be available at:"
        echo "http://localhost:5000/analytics"
        echo ""
        python3 src/main.py
        ;;
    *)
        echo "Goodbye!"
        exit 0
        ;;
esac
