#!/usr/bin/env bash
python visualize_detections.py --detections detections.json --images images --out output || python visualize_detections.py
echo "Annotated images saved to output/"
