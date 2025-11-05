"""
Multi-Image Human Detector

This script loads a pre-trained Faster R-CNN model (from torchvision) and runs it on all
images in an input directory. For each image it outputs a list of detected person bounding boxes
with their confidence scores. The output is a JSON file with the structure described in the
repository README.

Usage:
  python scripts/detect_people.py --input_dir images --output_json detections.json --threshold 0.5

"""

import argparse
import json
import os
import sys
from typing import List, Dict

from PIL import Image, ImageDraw, ImageFont

import torch
from torchvision import transforms as T


# Utility: Load a torchvision Faster R-CNN model with default weights whenever possible.
def load_detection_model(device: str = "cpu"):
    try:
        # Newer torchvision has typed weights
        from torchvision.models.detection import fasterrcnn_resnet50_fpn, FasterRCNN_ResNet50_FPN_Weights

        weights = FasterRCNN_ResNet50_FPN_Weights.DEFAULT
        model = fasterrcnn_resnet50_fpn(weights=weights)
        model.to(device)
        model.eval()
        # weights.transforms() returns a preprocessor we can re-use if needed
        transform = weights.transforms()
        return model, transform
    except Exception:
        # Fallback to older API
        from torchvision.models.detection import fasterrcnn_resnet50_fpn

        model = fasterrcnn_resnet50_fpn(pretrained=True)
        model.to(device)
        model.eval()
        transform = T.Compose([T.ToTensor()])
        return model, transform


# Detect people in a single image and return detection bboxes and confidences
def detect_people_in_image(model, transform, image_path: str, device: str = "cpu", threshold: float = 0.5) -> Dict:
    img = Image.open(image_path).convert("RGB")
    original_w, original_h = img.size

    # Apply transform pipeline to image
    try:
        # Newer transforms() often returns a dict-like mapping
        x = transform(img)
    except Exception:
        x = transform(img)

    if isinstance(x, dict) and "image" in x:
        x = x["image"]

    # Ensure proper tensor shape
    if isinstance(x, Image.Image):
        x = T.ToTensor()(x)

    x = x.to(device)

    with torch.no_grad():
        outputs = model([x])

    # outputs is a list, one entry per input image
    result = outputs[0]

    boxes = result.get("boxes")
    labels = result.get("labels")
    scores = result.get("scores")

    detections = []
    # COCO label for 'person' is 1
    for box, label, score in zip(boxes, labels, scores):
        if int(label.item()) == 1 and float(score.item()) >= threshold:
            x_min, y_min, x_max, y_max = box.tolist()
            # Clamp boxes to image boundaries
            x_min = max(0, int(round(x_min)))
            y_min = max(0, int(round(y_min)))
            x_max = min(original_w - 1, int(round(x_max)))
            y_max = min(original_h - 1, int(round(y_max)))

            detections.append({
                "x_min": x_min,
                "y_min": y_min,
                "x_max": x_max,
                "y_max": y_max,
                "confidence": float(score.item()),
            })

    return {
        "image_id": os.path.basename(image_path),
        "image_width": original_w,
        "image_height": original_h,
        "detections": detections,
    }


# Draw detections on image for quick visual debugging
def visualize_detections(image_path: str, detections: List[Dict], out_path: str):
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.load_default()
    except Exception:
        font = None

    for det in detections:
        x_min, y_min = det["x_min"], det["y_min"]
        x_max, y_max = det["x_max"], det["y_max"]
        conf = det.get("confidence", 0.0)
        draw.rectangle([x_min, y_min, x_max, y_max], outline=(255, 0, 0), width=2)
        label = f"{conf:.2f}"
        if font:
            try:
                bbox = draw.textbbox((0, 0), label, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
            except Exception:
                try:
                    text_width, text_height = draw.textsize(label, font=font)
                except Exception:
                    text_width, text_height = (len(label) * 6, 10)
        else:
            text_width, text_height = (len(label) * 6, 10)
        draw.rectangle([x_min, y_min - text_height, x_min + text_width, y_min], fill=(255, 0, 0))
        draw.text((x_min, y_min - text_height), label, fill=(255, 255, 255), font=font)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path)


def parse_args():
    parser = argparse.ArgumentParser(description="Detect persons in images and export detections as JSON.")
    parser.add_argument("--input_dir", type=str, default="images", help="Directory containing input images")
    parser.add_argument("--output_json", type=str, default="detections.json", help="Output JSON path")
    parser.add_argument("--threshold", type=float, default=0.5, help="Detection confidence threshold")
    parser.add_argument("--device", type=str, default="cpu", help="Device to run model on: cpu or cuda")
    parser.add_argument("--visualize", action="store_true", help="Save images with drawn bboxes to `images_out/`")
    parser.add_argument("--output_vis_dir", type=str, default="images_out", help="Directory to save visualization images")
    return parser.parse_args()


def main():
    args = parse_args()
    device = args.device if torch.cuda.is_available() or args.device == "cpu" else "cpu"
    print(f"Loading model on device {device}")
    model, transform = load_detection_model(device)

    image_files = [
        os.path.join(args.input_dir, p)
        for p in sorted(os.listdir(args.input_dir))
        if p.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".tiff"))
    ]

    all_results = []

    for img_path in image_files:
        print(f"Processing {img_path}")
        res = detect_people_in_image(model, transform, img_path, device=device, threshold=args.threshold)
        all_results.append({"image_id": res["image_id"], "detections": res["detections"]})

        if args.visualize:
            out_vis_path = os.path.join(args.output_vis_dir, res["image_id"]) if args.output_vis_dir else None
            if out_vis_path:
                visualize_detections(img_path, res["detections"], out_vis_path)

    with open(args.output_json, "w", encoding="utf-8") as fh:
        json.dump(all_results, fh, indent=2)

    print(f"Wrote detections for {len(all_results)} images to {args.output_json}")


if __name__ == "__main__":
    main()
