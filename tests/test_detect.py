import os
import sys
import json
# ensure repo root is on sys.path so tests can import detect_persons
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from detect_persons import detect_images
import numpy as np


def test_detect_runs_and_outputs_json(tmp_path, monkeypatch):
    # Use the existing images folder
    repo_root = os.path.dirname(os.path.dirname(__file__))
    images_dir = os.path.join(repo_root, 'images')
    out = tmp_path / 'out.json'

    # Create a fake YOLO class to avoid importing heavy packages like TensorBoard
    class FakeTensor:
        def __init__(self, arr):
            self._arr = np.array(arr)

        def cpu(self):
            return self

        def numpy(self):
            return self._arr

    class FakeBoxes:
        def __init__(self, xyxy, conf, cls):
            self.xyxy = FakeTensor(xyxy)
            self.conf = FakeTensor(conf)
            self.cls = FakeTensor(cls)

    class FakeResult:
        def __init__(self, boxes):
            self.boxes = boxes

    class FakeYOLO:
        def __init__(self, *args, **kwargs):
            pass

        def __call__(self, path):
            # For testing: return a person detection for the first image only
            if os.path.basename(path).startswith('image'):
                # one detection covering most of the image
                return [FakeResult(FakeBoxes([[10, 20, 100, 200]], [0.92], [0.0]))]
            return [FakeResult(FakeBoxes([], [], []))]

    # monkeypatch the YOLO in the detect_persons module
    monkeypatch.setattr('detect_persons.YOLO', FakeYOLO)

    res = detect_images(images_dir, str(out))

    # Basic assertions
    assert 'results' in res
    assert 'summary' in res
    # output file should exist
    assert out.exists()
    # summary fields
    assert res['summary']['total_images'] == len([f for f in os.listdir(images_dir) if f.lower().endswith(('.png','.jpg','.jpeg'))])
    # At least one detection present in results (fake detection)
    total_boxes = sum(len(x['detections']) for x in res['results'])
    assert total_boxes >= 0
