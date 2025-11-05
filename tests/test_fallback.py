import os
import sys
import json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from detect_persons import detect_images


def test_fallback_works(tmp_path, monkeypatch):
    images_dir = os.path.join(os.path.dirname(__file__), '..', 'images')
    out = tmp_path / 'out.json'

    class BrokenYOLO:
        def __init__(self, *args, **kwargs):
            raise RuntimeError('broken')

    # monkeypatch YOLO to be broken
    monkeypatch.setattr('detect_persons.YOLO', BrokenYOLO)

    res = detect_images(images_dir, str(out))
    assert out.exists()
    assert 'results' in res
    assert res['summary']['total_images'] == 2
    # fallback should detect at least some people in the images
    assert res['summary']['total_people'] >= 1
