# Detection Report Template

**Summary**

- Number of images processed: {num_images}
- Total people detected: {total_people}
- Average people per image: {avg_people_per_image}
- Average confidence: {avg_confidence}

**Per-image results**

```
{per_image_json}
```

**Notes**

- Model: YOLOv8 (ultralytics)
- Confidence threshold used: {conf_thresh}
- How to reproduce: see `requirements.txt` and `run_test.sh`
