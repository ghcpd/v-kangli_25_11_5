#!/usr/bin/env bash
# Usage: ./scripts/run_test.sh

set -e

INPUT_DIR=images
OUTPUT_JSON=detections.json
THRESHOLD=0.5
DEVICE=cpu

python scripts/detect_people.py --input_dir "$INPUT_DIR" --output_json "$OUTPUT_JSON" --threshold "$THRESHOLD" --device "$DEVICE" --visualize --output_vis_dir images_out

# Print summary
python - <<'PY'
import json
with open('detections.json','r') as fh:
    data = json.load(fh)

num_images = len(data)
num_people = sum(len(x['detections']) for x in data)
avg_people = num_people/num_images if num_images else 0
avg_conf = 0
n=0
for x in data:
    for d in x['detections']:
        avg_conf += d['confidence']
        n+=1
avg_conf = (avg_conf/n) if n else 0
print('--- Detection Summary ---')
print('Images processed:', num_images)
print('Total people detected:', num_people)
print('Average people per image:', avg_people)
print('Average confidence:', round(avg_conf,3))
PY
