import os
from typing import List, Dict
from PIL import Image
import numpy as np

def detect_with_torchvision(image_path: str, score_threshold: float = 0.5):
    """Simple fallback using torchvision's fasterrcnn model to detect people."""
    try:
        import torch
        import torchvision
        from torchvision.transforms import functional as TF
    except Exception:
        raise RuntimeError('torch and torchvision are required for fallback detector')

    model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
    model.eval()

    img = Image.open(image_path).convert('RGB')
    im = np.array(img)
    im_t = TF.to_tensor(im)

    with torch.no_grad():
        preds = model([im_t])[0]

    boxes = preds['boxes'].cpu().numpy()
    labels = preds['labels'].cpu().numpy()
    scores = preds['scores'].cpu().numpy()

    dets = []
    for (x1,y1,x2,y2), label, score in zip(boxes, labels, scores):
        # COCO person label is 1 in torchvision
        if int(label) != 1:
            continue
        if float(score) < score_threshold:
            continue
        dets.append({
            'x_min': int(round(x1)),
            'y_min': int(round(y1)),
            'x_max': int(round(x2)),
            'y_max': int(round(y2)),
            'confidence': round(float(score), 4)
        })
    return dets

if __name__ == '__main__':
    print('This is a fallback detector module')
