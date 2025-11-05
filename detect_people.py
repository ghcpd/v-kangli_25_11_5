import os
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any
import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime


class PersonDetector:
    """Person detection using YOLOv8."""
    
    PERSON_CLASS_ID = 0  # In COCO dataset, class 0 is 'person'
    SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
    
    def __init__(self, model_name: str = 'yolov8m.pt', confidence_threshold: float = 0.5):
        """
        Initialize detector with YOLO model.
        
        Args:
            model_name: YOLO model to use (yolov8n, yolov8s, yolov8m, yolov8l, yolov8x)
            confidence_threshold: Minimum confidence for detections (0.0-1.0)
        """
        self.model = YOLO(model_name)
        self.confidence_threshold = confidence_threshold
        self.stats = {
            'images_processed': 0,
            'total_detections': 0,
            'failed_images': []
        }
    
    def get_image_files(self, image_dir: str) -> List[Path]:
        """Get all image files from directory."""
        image_dir = Path(image_dir)
        if not image_dir.exists():
            raise FileNotFoundError(f"Image directory not found: {image_dir}")
        
        image_files = [
            f for f in image_dir.iterdir()
            if f.suffix.lower() in self.SUPPORTED_FORMATS
        ]
        return sorted(image_files)
    
    def detect_people(self, image_path: Path) -> Dict[str, Any]:
        """
        Detect people in a single image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with detection results
        """
        result = {
            'image_id': image_path.name,
            'image_path': str(image_path),
            'detections': [],
            'success': False,
            'error': None
        }
        
        try:
            # Run inference
            predictions = self.model(str(image_path), conf=self.confidence_threshold, verbose=False)
            
            # Extract person detections
            for pred in predictions:
                boxes = pred.boxes
                for box in boxes:
                    # Only keep person class (id=0)
                    if int(box.cls) == self.PERSON_CLASS_ID:
                        x_min, y_min, x_max, y_max = box.xyxy[0].tolist()
                        confidence = float(box.conf)
                        
                        detection = {
                            'x_min': int(round(x_min)),
                            'y_min': int(round(y_min)),
                            'x_max': int(round(x_max)),
                            'y_max': int(round(y_max)),
                            'confidence': round(confidence, 4)
                        }
                        result['detections'].append(detection)
            
            result['success'] = True
            
        except Exception as e:
            result['error'] = str(e)
            self.stats['failed_images'].append(str(image_path))
        
        return result
    
    def process_images(self, image_dir: str) -> List[Dict[str, Any]]:
        """
        Process all images in directory.
        
        Args:
            image_dir: Path to directory containing images
            
        Returns:
            List of detection results for each image
        """
        image_files = self.get_image_files(image_dir)
        results = []
        
        print(f"Processing {len(image_files)} images from {image_dir}...")
        
        for idx, image_path in enumerate(image_files, 1):
            print(f"  [{idx}/{len(image_files)}] Processing {image_path.name}...", end=' ')
            
            result = self.detect_people(image_path)
            results.append(result)
            
            if result['success']:
                num_people = len(result['detections'])
                self.stats['images_processed'] += 1
                self.stats['total_detections'] += num_people
                print(f"Found {num_people} person(s)")
            else:
                print(f"ERROR: {result['error']}")
        
        return results
    
    def calculate_statistics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate detection statistics."""
        successful_results = [r for r in results if r['success']]
        
        if not successful_results:
            return {
                'total_images_processed': 0,
                'total_detections': 0,
                'average_detections_per_image': 0.0,
                'average_confidence': 0.0,
                'failed_images': len(results)
            }
        
        total_detections = sum(len(r['detections']) for r in successful_results)
        all_confidences = []
        
        for result in successful_results:
            for detection in result['detections']:
                all_confidences.append(detection['confidence'])
        
        avg_confidence = np.mean(all_confidences) if all_confidences else 0.0
        
        return {
            'total_images_processed': len(successful_results),
            'total_detections': total_detections,
            'average_detections_per_image': round(total_detections / len(successful_results), 2),
            'average_confidence': round(float(avg_confidence), 4),
            'failed_images': len(results) - len(successful_results)
        }
    
    def save_results(self, results: List[Dict[str, Any]], output_dir: str) -> str:
        """
        Save detection results to JSON file.
        
        Args:
            results: Detection results
            output_dir: Directory to save results
            
        Returns:
            Path to output JSON file
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = output_dir / f'detections_{timestamp}.json'
        
        # Prepare output data
        output_data = {
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'model': 'YOLOv8m',
                'confidence_threshold': self.confidence_threshold
            },
            'results': results,
            'statistics': self.calculate_statistics(results)
        }
        
        with open(output_file, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        return str(output_file)


def main():
    parser = argparse.ArgumentParser(
        description='Detect people in images using YOLOv8'
    )
    parser.add_argument(
        '--input', '-i',
        type=str,
        default='images',
        help='Input directory containing images (default: images)'
    )
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='results',
        help='Output directory for results (default: results)'
    )
    parser.add_argument(
        '--confidence', '-c',
        type=float,
        default=0.5,
        help='Confidence threshold for detections (default: 0.5)'
    )
    parser.add_argument(
        '--model', '-m',
        type=str,
        default='yolov8m.pt',
        help='YOLO model to use (default: yolov8m.pt)'
    )
    
    args = parser.parse_args()
    
    # Initialize detector
    detector = PersonDetector(
        model_name=args.model,
        confidence_threshold=args.confidence
    )
    
    # Process images
    results = detector.process_images(args.input)
    
    # Save results
    output_file = detector.save_results(results, args.output)
    print(f"\nResults saved to: {output_file}")
    
    # Print statistics
    stats = detector.calculate_statistics(results)
    print("\n" + "="*50)
    print("DETECTION STATISTICS")
    print("="*50)
    print(f"Total images processed: {stats['total_images_processed']}")
    print(f"Total people detected: {stats['total_detections']}")
    print(f"Average people per image: {stats['average_detections_per_image']}")
    print(f"Average confidence: {stats['average_confidence']}")
    print(f"Failed images: {stats['failed_images']}")
    print("="*50)


if __name__ == '__main__':
    main()
