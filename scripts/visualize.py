from pathlib import Path
import json
from PIL import Image, ImageDraw
import argparse
import sys


def draw_boxes(image_path: Path, detections, output_dir: Path = None):
    im = Image.open(image_path).convert('RGB')
    draw = ImageDraw.Draw(im)
    for d in detections:
        draw.rectangle([d['x_min'], d['y_min'], d['x_max'], d['y_max']], outline='red', width=2)
    # save to output_dir if provided, otherwise to image folder
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / (image_path.stem + '_bbox.png')
    else:
        out_path = image_path.parent / (image_path.stem + '_bbox.png')
    im.save(out_path)
    return out_path


def visualize_from_json(detections_json: Path, images_dir: Path, output_dir: Path, min_confidence: float = 0.0):
    if not detections_json.exists():
        print(f"Detections JSON not found: {detections_json}")
        return []
    data = json.loads(detections_json.read_text())
    output_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    for item in data:
        image_name = item.get('image_id')
        image_path = images_dir / image_name
        if not image_path.exists():
            print(f"Image not found, skipping: {image_path}")
            continue
        detections = [d for d in item.get('detections', []) if d.get('confidence', 0.0) >= min_confidence]
        if not detections:
            print(f"No detections >= {min_confidence} for {image_name}, skipping")
            continue
        out = draw_boxes(image_path, detections, output_dir)
        print(f"Saved visualization: {out}")
        saved.append(str(out))
    return saved


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Draw bounding boxes from a detection JSON file')
    parser.add_argument('--images_dir', type=str, default='images', help='Path to images folder')
    parser.add_argument('--detections_json', type=str, default='outputs/detections.json', help='Path to detections JSON')
    parser.add_argument('--output_dir', type=str, default='outputs', help='Path to save visualization images')
    parser.add_argument('--min_confidence', type=float, default=0.0, help='Minimum confidence to visualize')
    args = parser.parse_args()

    visualizations = visualize_from_json(Path(args.detections_json), Path(args.images_dir), Path(args.output_dir), args.min_confidence)
    if not visualizations:
        print('No visualizations created. Make sure detections JSON exists and points to valid images.')
    else:
        print(f"Created {len(visualizations)} visualization(s)")
