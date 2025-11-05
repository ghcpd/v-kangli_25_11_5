# Object Detection System - Complete Guide

## Overview

This system detects human figures in images using YOLOv8 (state-of-the-art real-time object detection).

## Features

- **High-Performance Detection**: Uses YOLOv8 medium model for accurate person detection
- **Batch Processing**: Process multiple images efficiently
- **Confidence Filtering**: Configurable confidence thresholds
- **JSON Output**: Structured detection results with bounding boxes
- **Comprehensive Testing**: Unit tests, integration tests, and automated test runners
- **Docker Support**: Containerized deployment option
- **Statistical Analysis**: Detailed detection statistics and reporting

## Quick Start

### Windows Setup

#### Option 1: Batch File (Recommended for beginners)
```batch
setup.bat
```

#### Option 2: PowerShell
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\setup.ps1
```

#### Option 3: Manual Setup
```bash
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
```

### Linux/Mac Setup

```bash
./setup.sh
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Basic Detection

Process all images in the `images/` directory:

```bash
python detect_people.py --input images --output results/detections
```

### Advanced Options

```bash
python detect_people.py \
    --input path/to/images \
    --output path/to/results \
    --confidence 0.6 \
    --model yolov8m.pt
```

#### Parameters:
- `--input, -i`: Input directory (default: `images`)
- `--output, -o`: Output directory (default: `results`)
- `--confidence, -c`: Confidence threshold 0-1 (default: 0.5)
- `--model, -m`: YOLO model to use (default: `yolov8m.pt`)

Available models:
- `yolov8n.pt` - Nano (smallest, fastest)
- `yolov8s.pt` - Small
- `yolov8m.pt` - Medium (recommended balance)
- `yolov8l.pt` - Large
- `yolov8x.pt` - Extra Large (most accurate)

### Output Format

Detection results are saved as JSON:

```json
{
  "metadata": {
    "timestamp": "2024-11-05T10:30:45.123456",
    "model": "YOLOv8m",
    "confidence_threshold": 0.5
  },
  "results": [
    {
      "image_id": "street_001.jpg",
      "image_path": "/path/to/images/street_001.jpg",
      "success": true,
      "detections": [
        {
          "x_min": 34,
          "y_min": 50,
          "x_max": 120,
          "y_max": 310,
          "confidence": 0.95
        },
        {
          "x_min": 200,
          "y_min": 80,
          "x_max": 280,
          "y_max": 320,
          "confidence": 0.87
        }
      ]
    }
  ],
  "statistics": {
    "total_images_processed": 1,
    "total_detections": 2,
    "average_detections_per_image": 2.0,
    "average_confidence": 0.91,
    "failed_images": 0
  }
}
```

## Testing

### Run All Tests

#### Windows (Batch):
```batch
run_test.bat
```

#### Windows (PowerShell):
```powershell
.\run_test.ps1
```

#### Linux/Mac:
```bash
python run_test.py
```

### Run Specific Tests

Unit tests only:
```bash
pytest tests/test_detector.py -v
```

Test with coverage:
```bash
pytest tests/ --cov=detect_people --cov-report=html
```

## Docker Usage

### Build Image

```bash
docker build -t person-detector .
```

### Run Detection

```bash
docker run \
  -v $(pwd)/images:/app/images \
  -v $(pwd)/results:/app/results \
  person-detector
```

## Project Structure

```
v-kangli_25_11_5/
├── detect_people.py          # Main detection script
├── run_test.py              # One-click test runner
├── run_tests.py             # Comprehensive test runner
├── requirements.txt         # Python dependencies
├── setup.sh                 # Linux/Mac setup script
├── setup.bat                # Windows batch setup
├── setup.ps1                # Windows PowerShell setup
├── Dockerfile               # Docker configuration
├── tests/
│   ├── test_detector.py     # Unit tests
│   └── conftest.py          # Pytest configuration
├── images/                  # Input images directory
│   ├── image.png
│   └── image1.png
├── results/                 # Output directory
│   ├── detections/          # Detection JSON results
│   ├── reports/             # Detection reports
│   └── test_reports/        # Test execution reports
└── README.md                # Project documentation
```

## Key Components

### PersonDetector Class

Main class for detection operations:

```python
from detect_people import PersonDetector

# Initialize detector
detector = PersonDetector(
    model_name='yolov8m.pt',
    confidence_threshold=0.5
)

# Detect in single image
result = detector.detect_people('path/to/image.jpg')

# Batch process
results = detector.process_images('path/to/images/')

# Save results
output_file = detector.save_results(results, 'output/dir')

# Get statistics
stats = detector.calculate_statistics(results)
```

## Output Statistics

After processing, you'll get:

- **Total images processed**: Number of successfully processed images
- **Total detections**: Total number of people found across all images
- **Average detections per image**: Mean people per image
- **Average confidence**: Mean confidence score across all detections
- **Failed images**: Number of images that failed to process

## Performance Notes

- **Model sizes**: Nano (fastest) → Extra Large (most accurate)
- **Confidence threshold**: Lower = more detections but higher false positives
- **GPU acceleration**: Automatically uses CUDA if available (faster)
- **Memory usage**: ~2GB for yolov8m on GPU, varies by model

## Troubleshooting

### Common Issues

#### Module not found error
```bash
pip install -r requirements.txt
```

#### CUDA/GPU not recognized
```bash
# Use CPU only
python detect_people.py --input images --output results --device cpu
```

#### Out of memory
Use smaller model:
```bash
python detect_people.py --model yolov8n.pt --input images --output results
```

#### No detections found
Try lowering confidence threshold:
```bash
python detect_people.py --input images --output results --confidence 0.3
```

## Requirements

- Python 3.8+
- CUDA 11.6+ (optional, for GPU acceleration)
- RAM: 4GB minimum (8GB+ recommended)
- Disk: 2GB for models and dependencies

## License

This project uses YOLOv8 from Ultralytics (AGPL v3).

## Support

For issues or questions, check:
1. Test reports in `results/test_reports/`
2. Detection logs in stdout
3. Requirements installation logs

## Advanced Configuration

See `detect_people.py` for full API documentation and customization options.
