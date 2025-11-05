#!/usr/bin/env bash
python detect_persons.py --input images --output detections.json
python - << 'PY'
import json
with open('detections.json') as f:
    r=json.load(f)
print('Report:')
print('Total images:', r['summary']['total_images'])
print('Total people:', r['summary']['total_people'])
print('Avg per image:', r['summary']['avg_per_image'])
print('Avg confidence:', r['summary']['avg_confidence'])
PY
