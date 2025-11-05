#!/bin/bash
# Setup script for object detection environment

set -e

echo "=== Setting up Object Detection Environment ==="

# Create virtual environment if using venv (alternative to pip install)
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment (for bash/Linux)
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

# Install requirements
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "Creating output directories..."
mkdir -p results
mkdir -p results/detections
mkdir -p results/reports
mkdir -p results/test_reports

# Download YOLO model weights (optional - will auto-download on first run)
echo "Preparing YOLO model..."
python -c "from ultralytics import YOLO; YOLO('yolov8m.pt')"

echo "=== Setup completed successfully! ==="
echo ""
echo "To run detection:"
echo "  python detect_people.py --input images --output results/detections"
echo ""
echo "To run tests:"
echo "  pytest tests/ -v"
echo ""
echo "To run with Docker:"
echo "  docker build -t person-detector ."
echo "  docker run -v \$(pwd)/images:/app/images -v \$(pwd)/results:/app/results person-detector"
