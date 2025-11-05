import os
import json
from PIL import Image, ImageDraw, ImageFont


def visualize(detections_json='detections.json', images_dir='images', out_dir='output'):
    os.makedirs(out_dir, exist_ok=True)
    with open(detections_json) as f:
        data = json.load(f)

    for item in data['results']:
        image_id = item['image_id']
        img_path = os.path.join(images_dir, image_id)
        if not os.path.exists(img_path):
            print('Missing image', img_path)
            continue
        img = Image.open(img_path).convert('RGB')
        draw = ImageDraw.Draw(img)
        for det in item['detections']:
            draw.rectangle([det['x_min'], det['y_min'], det['x_max'], det['y_max']], outline='red', width=2)
            draw.text((det['x_min'], det['y_min'] - 10), f"{det['confidence']:.2f}", fill='yellow')
        img.save(os.path.join(out_dir, image_id))


if __name__ == '__main__':
    visualize()
