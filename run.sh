#!/usr/bin/env bash
# Run detection on provided images and print summary
python detect_persons.py --input images --output detections.json
python - << 'PY'
import json
r=json.load(open('detections.json'))
print('Total images:', r['summary']['total_images'])
print('Total people:', r['summary']['total_people'])
print('Avg per image:', r['summary']['avg_per_image'])
print('Avg confidence:', r['summary']['avg_confidence'])
PY
