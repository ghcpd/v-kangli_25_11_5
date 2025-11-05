import argparse
import json
import os
from pathlib import Path

import cv2
import numpy as np

try:
    from ultralytics import YOLO
except Exception:
    YOLO = None


def non_max_suppression_fast(boxes, scores, overlapThresh=0.65):
    if len(boxes) == 0:
        return []

    boxes = np.array(boxes)
    scores = np.array(scores)

    x1 = boxes[:, 0]
    y1 = boxes[:, 1]
    x2 = boxes[:, 2]
    y2 = boxes[:, 3]

    areas = (x2 - x1 + 1) * (y2 - y1 + 1)
    order = scores.argsort()[::-1]

    keep = []
    while order.size > 0:
        i = order[0]
        keep.append(i)
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])

        w = np.maximum(0.0, xx2 - xx1 + 1)
        h = np.maximum(0.0, yy2 - yy1 + 1)
        inter = w * h
        ovr = inter / (areas[i] + areas[order[1:]] - inter)

        inds = np.where(ovr <= overlapThresh)[0]
        order = order[inds + 1]

    return keep


def detect_with_hog(img_path, conf_thresh=0.25):
    img = cv2.imread(str(img_path))
    if img is None:
        return []
    hog = cv2.HOGDescriptor()
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

    rects, weights = hog.detectMultiScale(img, winStride=(8, 8), padding=(16, 16), scale=1.05)

    boxes = []
    scores = []
    for (x, y, w, h), weight in zip(rects, weights):
        x1, y1, x2, y2 = int(x), int(y), int(x + w), int(y + h)
        boxes.append([x1, y1, x2, y2])
        scores.append(float(weight))

    if len(boxes) == 0:
        return []

    # normalize scores to [0,1]
    max_s = max(scores) if scores else 1.0
    norm_scores = [min(1.0, s / max_s) for s in scores]

    keep_idx = non_max_suppression_fast(boxes, np.array(norm_scores), overlapThresh=0.65)

    detections = []
    for i in keep_idx:
        conf = norm_scores[i]
        if conf < conf_thresh:
            continue
        x1, y1, x2, y2 = boxes[i]
        detections.append({
            'x_min': int(x1),
            'y_min': int(y1),
            'x_max': int(x2),
            'y_max': int(y2),
            'confidence': float(round(conf, 4)),
        })

    return detections


def detect_with_yolo(img_path, conf_thresh=0.25):
    if YOLO is None:
        raise RuntimeError('ultralytics not available')
    model = YOLO('yolov8n.pt')
    res = model(str(img_path), imgsz=640, conf=conf_thresh, classes=[0])
    detections = []
    for r in res:
        boxes = getattr(r, 'boxes', None)
        if boxes is None:
            continue
        try:
            xyxy = boxes.xyxy.cpu().numpy()
            confs = boxes.conf.cpu().numpy()
        except Exception:
            xyxy = np.array(boxes.xyxy)
            confs = np.array(boxes.conf)

        for (x1, y1, x2, y2), c in zip(xyxy, confs):
            detections.append({
                'x_min': int(round(float(x1))),
                'y_min': int(round(float(y1))),
                'x_max': int(round(float(x2))),
                'y_max': int(round(float(y2))),
                'confidence': float(round(float(c), 4)),
            })

    return detections


def run_detection(source_dir: str, output_dir: str, conf_thresh: float = 0.25, method: str = 'hog'):
    source = Path(source_dir)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    images = sorted([p for p in source.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png')])

    all_results = []
    total_people = 0
    confidences = []

    for img_path in images:
        img_id = img_path.name
        try:
            if method == 'yolo':
                detections = detect_with_yolo(img_path, conf_thresh)
            else:
                detections = detect_with_hog(img_path, conf_thresh)
        except Exception as e:
            detections = []

        for det in detections:
            total_people += 1
            confidences.append(det['confidence'])

        all_results.append({'image_id': img_id, 'detections': detections})

    out_json = output / 'detections.json'
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2)

    num_images = len(images)
    avg_per_image = total_people / num_images if num_images else 0.0
    avg_conf = float(np.mean(confidences)) if confidences else 0.0

    summary = {
        'num_images': num_images,
        'total_people': total_people,
        'avg_people_per_image': avg_per_image,
        'avg_confidence': float(round(avg_conf, 4)),
    }

    with open(output / 'summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)

    return all_results, summary


def main():
    parser = argparse.ArgumentParser(description='Person detector that outputs JSON bboxes for each image')
    parser.add_argument('--source', type=str, default='images', help='Source images folder')
    parser.add_argument('--output', type=str, default='results', help='Output folder for JSON results')
    parser.add_argument('--conf', type=float, default=0.25, help='Confidence threshold')
    parser.add_argument('--method', type=str, choices=['hog', 'yolo'], default=os.environ.get('DETECTOR_METHOD', 'hog'), help='Detection method')

    args = parser.parse_args()

    results, summary = run_detection(args.source, args.output, args.conf, args.method)

    print('Detection finished.')
    print('Summary:', summary)


if __name__ == '__main__':
    main()
