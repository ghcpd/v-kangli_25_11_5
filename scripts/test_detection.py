"""
Basic tests for detect_people script
- Ensures output is valid JSON
- Ensures each detection dict has required keys
- Ensures coordinates are within image bounds

"""

import json
import os
from PIL import Image


def validate_detections(json_path: str, image_dir: str):
    with open(json_path, 'r') as fh:
        data = json.load(fh)

    for entry in data:
        image_id = entry.get('image_id')
        img_path = os.path.join(image_dir, image_id)
        assert os.path.exists(img_path), f"Image {image_id} not found"
        img = Image.open(img_path)
        w, h = img.size
        for d in entry.get('detections', []):
            for k in ['x_min','y_min','x_max','y_max','confidence']:
                assert k in d, f"Missing {k} in detection"
            assert 0 <= d['x_min'] < w
            assert 0 <= d['x_max'] < w
            assert 0 <= d['y_min'] < h
            assert 0 <= d['y_max'] < h
            assert d['x_min'] <= d['x_max']
            assert d['y_min'] <= d['y_max']
            assert 0.0 <= d['confidence'] <= 1.0

if __name__ == '__main__':
    validate_detections('detections.json', 'images')
    print('All tests passed')
