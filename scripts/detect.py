#!/usr/bin/env python3
"""
Detect people in images using a pre-trained torchvision Faster R-CNN model.
Saves detections to a JSON file and prints summary statistics.
"""
import argparse
import json
import os
from pathlib import Path
from typing import List, Dict

import numpy as np
from PIL import Image

import torch
from torchvision.models.detection import fasterrcnn_resnet50_fpn, FasterRCNN_ResNet50_FPN_Weights


def load_model(device: torch.device):
    # use recommended weights and transforms for torchvision
    weights = FasterRCNN_ResNet50_FPN_Weights.DEFAULT
    model = fasterrcnn_resnet50_fpn(weights=weights)
    model.to(device)
    model.eval()
    transform = weights.transforms()
    return model, transform


def detect_people_in_image(model, transform, image: Image.Image, device: torch.device, threshold: float = 0.5):
    img_t = transform(image).to(device)
    with torch.no_grad():
        outputs = model([img_t])
    out = outputs[0]
    boxes = out["boxes"].cpu().numpy()
    labels = out["labels"].cpu().numpy()
    scores = out["scores"].cpu().numpy()

    # COCO class 1 is person
    people = []
    for box, label, score in zip(boxes, labels, scores):
        if label == 1 and score >= threshold:
            x_min, y_min, x_max, y_max = map(int, box.tolist())
            # clamp to image bounds
            x_min = max(0, x_min)
            y_min = max(0, y_min)
            x_max = min(image.width - 1, x_max)
            y_max = min(image.height - 1, y_max)
            people.append({
                "x_min": int(x_min),
                "y_min": int(y_min),
                "x_max": int(x_max),
                "y_max": int(y_max),
                "confidence": float(round(float(score), 4)),
            })
    return people


def process_folder(images_dir: Path, output_json: Path, threshold: float = 0.5, device_name: str = "cpu"):
    device = torch.device(device_name)
    model, transform = load_model(device)

    image_files = sorted([p for p in images_dir.iterdir() if p.suffix.lower() in [".jpg", ".jpeg", ".png"]])
    results = []
    total_people = 0
    confidences = []

    for image_path in image_files:
        image = Image.open(image_path).convert("RGB")
        detections = detect_people_in_image(model, transform, image, device, threshold)
        results.append({"image_id": image_path.name, "detections": detections})
        total_people += len(detections)
        confidences.extend([d["confidence"] for d in detections])

    # save results
    output_json.parent.mkdir(parents=True, exist_ok=True)
    with open(output_json, "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2)

    # statistics
    stats = {
        "total_images": len(image_files),
        "total_people": total_people,
        "avg_people_per_image": round(total_people / max(len(image_files), 1), 4),
        "avg_confidence": round(float(np.mean(confidences)) if len(confidences) > 0 else 0.0, 4),
    }

    print(json.dumps(stats, indent=2))
    return results, stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Detect people in a folder of images and store JSON results")
    parser.add_argument("--images_dir", type=str, default="images", help="Path to folder with images")
    parser.add_argument("--output", type=str, default="outputs/detections.json", help="Output JSON file path")
    parser.add_argument("--threshold", type=float, default=0.5, help="Detection confidence threshold")
    parser.add_argument("--device", type=str, default="cpu", help="Torch device (cpu or cuda)")
    args = parser.parse_args()

    results, stats = process_folder(Path(args.images_dir), Path(args.output), args.threshold, args.device)

    # brief summary
    print("\nSummary:\n")
    print(f"Total number of images processed: {stats['total_images']}")
    print(f"Total number of people detected: {stats['total_people']}")
    print(f"Average number of people per image: {stats['avg_people_per_image']}")
    print(f"Average confidence score: {stats['avg_confidence']}")
