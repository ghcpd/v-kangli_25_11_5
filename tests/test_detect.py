import json
from pathlib import Path


def test_json_format():
    out = Path("outputs/detections.json")
    assert out.exists(), "Output JSON not found. Run scripts/detect.py first"
    data = json.loads(out.read_text())
    assert isinstance(data, list)
    for item in data:
        assert "image_id" in item
        assert "detections" in item
        assert isinstance(item["detections"], list)
        for d in item["detections"]:
            assert {"x_min","y_min","x_max","y_max","confidence"} <= set(d.keys())
            assert 0.0 <= d["confidence"] <= 1.0


if __name__ == '__main__':
    test_json_format()
    print('OK')
