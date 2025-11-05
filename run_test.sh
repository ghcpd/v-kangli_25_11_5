#!/usr/bin/env bash
set -e
python -m pip install -r requirements.txt
python detector.py --source images --output results --conf 0.25
echo "Results written to results/detections.json and results/summary.json"
