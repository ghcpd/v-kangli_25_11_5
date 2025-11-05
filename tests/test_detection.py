import json
import os


def test_results_exist():
    assert os.path.exists('results/detections.json'), 'detections.json missing'
    assert os.path.exists('results/summary.json'), 'summary.json missing'


def test_json_structure():
    with open('results/detections.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    assert isinstance(data, list), 'detections.json should be a list of image objects'
    for item in data:
        assert 'image_id' in item
        assert 'detections' in item
        assert isinstance(item['detections'], list)
        for det in item['detections']:
            for k in ('x_min', 'y_min', 'x_max', 'y_max', 'confidence'):
                assert k in det
            assert 0.0 <= det['confidence'] <= 1.0
