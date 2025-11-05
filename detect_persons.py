import os
import json
import argparse
from typing import List, Dict

try:
    from ultralytics import YOLO
except Exception:
    YOLO = None

from PIL import Image
import numpy as np


def detect_images(input_dir: str, output_json: str, model_name: str = 'yolov8n.pt') -> Dict:
    """Detect persons in all images under input_dir using Ultralytics YOLOv8.

    Returns dict with per-image detections and summary statistics.
    Uses a torchvision fallback if Ultralytics raises integration imports issues.
    """
    fallback = False
    try:
        model = YOLO(model_name) if YOLO is not None else None
    except Exception as e:
        # log and fallback to torchvision
        print('Ultralytics failed to initialize, falling back to torchvision detector:', e)
        model = None
        fallback = True

    image_paths = []
    for fn in os.listdir(input_dir):
        if fn.lower().endswith(('.png', '.jpg', '.jpeg')):
            image_paths.append(os.path.join(input_dir, fn))
    image_paths.sort()

    outputs = []
    total_people = 0
    total_conf = 0.0

    for path in image_paths:
        img = Image.open(path).convert('RGB')
        width, height = img.size

        detections = []
        if not fallback and model is not None:
            try:
                results = model(path)
            except Exception as e:
                print('Ultralytics model inference failed, switching to fallback for this image:', e)
                results = []
            # results is list of results (one per input image)
            for r in results:
                boxes = r.boxes
                if boxes is None:
                    continue
                for box, conf, cls in zip(boxes.xyxy.cpu().numpy(), boxes.conf.cpu().numpy(), boxes.cls.cpu().numpy()):
                    # class 0 in COCO is 'person'
                    if int(cls) != 0:
                        continue
                    x_min, y_min, x_max, y_max = map(float, box)
                    # Clip to image boundaries and convert to ints
                    x_min = int(max(0, round(x_min)))
                    y_min = int(max(0, round(y_min)))
                    x_max = int(min(width - 1, round(x_max)))
                    y_max = int(min(height - 1, round(y_max)))
                    conf = float(conf)
                    detections.append({
                        'x_min': x_min,
                        'y_min': y_min,
                        'x_max': x_max,
                        'y_max': y_max,
                        'confidence': round(conf, 4)
                    })
                    total_people += 1
                    total_conf += conf

            # If the ultralytics inference returned nothing, we attempt the fallback
            if len(detections) == 0:
                try:
                    from detector_fallback import detect_with_torchvision
                    dets = detect_with_torchvision(path, score_threshold=0.45)
                    for d in dets:
                        detections.append(d)
                        total_people += 1
                        total_conf += d['confidence']
                except Exception as e:
                    print('Fallback detector error:', e)
        else:
            # Fallback to torchvision detector
            try:
                from detector_fallback import detect_with_torchvision
                dets = detect_with_torchvision(path, score_threshold=0.45)
                for d in dets:
                    detections.append(d)
                    total_people += 1
                    total_conf += d['confidence']
            except Exception as e:
                print('Fallback detector error:', e)

        outputs.append({
            'image_id': os.path.basename(path),
            'detections': detections
        })

    total_images = len(image_paths)
    avg_per_image = float(total_people) / total_images if total_images else 0.0
    avg_confidence = float(total_conf) / total_people if total_people else 0.0

    result = {
        'results': outputs,
        'summary': {
            'total_images': total_images,
            'total_people': total_people,
            'avg_per_image': round(avg_per_image, 4),
            'avg_confidence': round(avg_confidence, 4)
        }
    }

    with open(output_json, 'w') as f:
        json.dump(result, f, indent=2)

    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Detect persons in a folder of images')
    parser.add_argument('--input', '-i', default='images', help='Input images folder')
    parser.add_argument('--output', '-o', default='detections.json', help='Output JSON file')
    parser.add_argument('--model', '-m', default='yolov8n.pt', help='Model name or path to weights')
    args = parser.parse_args()

    res = detect_images(args.input, args.output, args.model)
    print('Detection complete. Results written to', args.output)
    print('Summary:', res['summary'])
