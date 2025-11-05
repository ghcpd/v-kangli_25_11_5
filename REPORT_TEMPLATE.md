# Detection Report Template

Project: Multi-Image Human Detection

## Summary
- Total images processed: {{total_images}}
- Total people detected: {{total_people}}
- Average people per image: {{avg_per_image}}
- Average detection confidence: {{avg_confidence}}

## Per Image Details
{{#results}}
- Image: {{image_id}}
  - Detections: {{detections.length}}
  {{#detections}}
  - - bbox: ({{x_min}},{{y_min}}) - ({{x_max}},{{y_max}}) conf={{confidence}}
  {{/detections}}
{{/results}}

## Notes
- Provide dataset details, configuration and model used.
