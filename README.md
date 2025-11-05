# Multi-Image Human Detection and Confidence Export

This project detects human figures in images (folder `images/`) and outputs a JSON file `detections.json` containing per-image bounding boxes and confidence scores. The script uses Ultralytics YOLOv8 by default and falls back to torchvision Faster R-CNN if Ultralytics is unavailable or triggers integration import issues.

Usage
-----
1. Create a Python virtual environment and activate it (example):
   - Windows PowerShell: `python -m venv venv && .\venv\Scripts\Activate.ps1`
2. Install dependencies: `pip install -r requirements.txt`
3. Run detection: `python detect_persons.py --input images --output detections.json`
4. Verify results: `type detections.json` (Windows PowerShell) or `cat detections.json` (other shells)

Docker
------
Build and run:

  docker build -t human-detector .
  docker run --rm -v $(pwd)/images:/app/images -v $(pwd)/detections.json:/app/detections.json human-detector

Output format
-------------
The output JSON has the structure:

{
  "results": [
    { "image_id": "image.png", "detections": [ {"x_min": 0, "y_min": 0, "x_max": 10, "y_max": 20, "confidence": 0.95} ] },
    ...
  ],
  "summary": {
    "total_images": 2,
    "total_people": 5,
    "avg_per_image": 2.5,
    "avg_confidence": 0.87
  }
}

Testing
-------
Run unit tests using pytest:

  pytest -q

Implementation notes
--------------------
- The script attempts to use Ultralytics YOLOv8 (ultralytics package). If that fails (e.g., due to tensorboard or tensorflow import issues), it will fall back to a torchvision Faster R-CNN model.
- The fallback detector requires `torch` and `torchvision`.