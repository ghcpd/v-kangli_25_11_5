#!/usr/bin/env python
"""
Visualization script for person detection results
Displays images with bounding boxes and confidence scores
"""

import json
import cv2
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches


class DetectionVisualizer:
    """Visualize detection results on images"""
    
    @staticmethod
    def load_detections(json_file):
        """Load detection results from JSON file"""
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    
    @staticmethod
    def draw_boxes_opencv(image_path, detections, output_path=None):
        """Draw bounding boxes on image using OpenCV"""
        # Read image
        img = cv2.imread(str(image_path))
        if img is None:
            print(f"Error: Could not read image {image_path}")
            return None
        
        height, width = img.shape[:2]
        
        # Draw each detection
        for i, detection in enumerate(detections, 1):
            x_min = int(detection['x_min'])
            y_min = int(detection['y_min'])
            x_max = int(detection['x_max'])
            y_max = int(detection['y_max'])
            confidence = detection['confidence']
            
            # Draw rectangle
            color = (0, 255, 0)  # Green
            thickness = 2
            cv2.rectangle(img, (x_min, y_min), (x_max, y_max), color, thickness)
            
            # Draw label
            label = f"Person {i}: {confidence:.2%}"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.5
            text_color = (0, 255, 0)
            text_thickness = 1
            
            # Put text background
            text_size = cv2.getTextSize(label, font, font_scale, text_thickness)[0]
            cv2.rectangle(img, 
                         (x_min, y_min - text_size[1] - 4),
                         (x_min + text_size[0] + 4, y_min),
                         color, -1)
            
            cv2.putText(img, label, (x_min + 2, y_min - 2), 
                       font, font_scale, (0, 0, 0), text_thickness)
        
        # Save if output path provided
        if output_path:
            cv2.imwrite(str(output_path), img)
            print(f"Saved: {output_path}")
        
        return img
    
    @staticmethod
    def visualize_detections_matplotlib(json_file, images_dir='images', output_dir='results/visualizations'):
        """Create matplotlib visualization of all detections"""
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Load detections
        data = DetectionVisualizer.load_detections(json_file)
        results = data.get('results', [])
        
        # Process each image
        for result in results:
            if not result.get('success'):
                continue
            
            image_id = result['image_id']
            image_path = Path(images_dir) / image_id
            
            if not image_path.exists():
                print(f"Warning: Image not found {image_path}")
                continue
            
            # Read image
            img = cv2.imread(str(image_path))
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Create figure
            fig, ax = plt.subplots(figsize=(12, 8))
            ax.imshow(img_rgb)
            
            # Draw detections
            detections = result.get('detections', [])
            colors = plt.cm.tab10(np.linspace(0, 1, len(detections)))
            
            for i, detection in enumerate(detections):
                x_min = detection['x_min']
                y_min = detection['y_min']
                x_max = detection['x_max']
                y_max = detection['y_max']
                confidence = detection['confidence']
                
                width = x_max - x_min
                height = y_max - y_min
                
                # Draw rectangle
                rect = patches.Rectangle((x_min, y_min), width, height,
                                        linewidth=2, edgecolor=colors[i], facecolor='none')
                ax.add_patch(rect)
                
                # Add label
                label = f"Person {i+1}\n{confidence:.2%}"
                ax.text(x_min, y_min - 5, label, 
                       bbox=dict(boxstyle='round', facecolor=colors[i], alpha=0.7),
                       fontsize=10, color='white', fontweight='bold')
            
            ax.set_title(f"{image_id} - {len(detections)} People Detected", fontsize=14, fontweight='bold')
            ax.axis('off')
            plt.tight_layout()
            
            # Save figure
            output_file = Path(output_dir) / f"{image_id.split('.')[0]}_detected.png"
            plt.savefig(output_file, dpi=150, bbox_inches='tight')
            print(f"Saved visualization: {output_file}")
            plt.close()
    
    @staticmethod
    def create_summary_image(json_file, images_dir='images', output_path='results/detection_summary.png'):
        """Create a summary image with all detections"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Load detections
        data = DetectionVisualizer.load_detections(json_file)
        results = data.get('results', [])
        stats = data.get('statistics', {})
        
        # Load and process images
        images = []
        for result in results:
            if not result.get('success'):
                continue
            
            image_id = result['image_id']
            image_path = Path(images_dir) / image_id
            
            if not image_path.exists():
                continue
            
            img = cv2.imread(str(image_path))
            img_copy = img.copy()
            
            # Draw detections
            for detection in result.get('detections', []):
                x_min, y_min = int(detection['x_min']), int(detection['y_min'])
                x_max, y_max = int(detection['x_max']), int(detection['y_max'])
                conf = detection['confidence']
                
                cv2.rectangle(img_copy, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)
                cv2.putText(img_copy, f"{conf:.0%}", (x_min, y_min-5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            images.append(img_copy)
        
        if not images:
            print("No images to process")
            return
        
        # Create grid
        rows = len(images)
        cols = 1
        
        fig, axes = plt.subplots(rows, cols, figsize=(12, 6*rows))
        if rows == 1:
            axes = [axes]
        
        for idx, (ax, img) in enumerate(zip(axes, images)):
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            ax.imshow(img_rgb)
            
            result = results[idx]
            num_detected = len(result.get('detections', []))
            
            ax.set_title(f"{result['image_id']} - {num_detected} People Detected", 
                        fontsize=12, fontweight='bold')
            ax.axis('off')
        
        # Add summary text
        fig.suptitle(f"Detection Summary: {stats.get('total_detections')} People, "
                    f"{stats.get('average_confidence'):.2%} Avg Confidence",
                    fontsize=14, fontweight='bold', y=0.98)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"Saved summary: {output_path}")
        plt.close()


def main():
    """Main visualization function"""
    
    json_file = 'results/detections/detections_20251105_163343.json'
    images_dir = 'images'
    output_dir = 'results/visualizations'
    
    print("="*60)
    print("DETECTION VISUALIZATION")
    print("="*60)
    
    # Check if JSON file exists
    if not Path(json_file).exists():
        print(f"Error: Detection file not found: {json_file}")
        print("Please run detection first: python detect_people.py")
        return
    
    visualizer = DetectionVisualizer()
    
    # Create individual visualizations
    print("\nGenerating individual visualizations...")
    visualizer.visualize_detections_matplotlib(json_file, images_dir, output_dir)
    
    # Create summary visualization
    print("\nGenerating summary visualization...")
    visualizer.create_summary_image(json_file, images_dir, 'results/detection_summary.png')
    
    # Create OpenCV versions
    print("\nGenerating OpenCV visualizations...")
    data = visualizer.load_detections(json_file)
    
    for result in data.get('results', []):
        if not result.get('success'):
            continue
        
        image_id = result['image_id']
        image_path = Path(images_dir) / image_id
        
        if image_path.exists():
            output_path = Path(output_dir) / f"{image_id.split('.')[0]}_boxes.jpg"
            visualizer.draw_boxes_opencv(image_path, result.get('detections', []), output_path)
    
    print("\n" + "="*60)
    print("Visualizations saved to: " + output_dir)
    print("="*60)
    
    # Print summary
    stats = data.get('statistics', {})
    print(f"\nSummary:")
    print(f"  Total Images: {stats.get('total_images_processed')}")
    print(f"  Total People: {stats.get('total_detections')}")
    print(f"  Avg Confidence: {stats.get('average_confidence'):.2%}")


if __name__ == '__main__':
    main()
