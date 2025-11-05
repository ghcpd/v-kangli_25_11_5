import json
from pathlib import Path
import cv2


def annotate(detections_json: str, images_dir: str, out_dir: str):
    det_path = Path(detections_json)
    images_dir = Path(images_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    with open(det_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    for item in data:
        img_name = item['image_id']
        img_path = images_dir / img_name
        if not img_path.exists():
            continue
        img = cv2.imread(str(img_path))
        if img is None:
            continue

        for det in item.get('detections', []):
            x1, y1, x2, y2 = det['x_min'], det['y_min'], det['x_max'], det['y_max']
            conf = det.get('confidence', 0.0)
            color = (0, 255, 0)
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            text = f"{conf:.2f}"
            cv2.putText(img, text, (x1, max(y1 - 6, 12)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

        out_path = out_dir / img_name
        cv2.imwrite(str(out_path), img)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--detections', default='results/detections.json')
    parser.add_argument('--images', default='images')
    parser.add_argument('--out', default='results/annotated')
    args = parser.parse_args()
    annotate(args.detections, args.images, args.out)
