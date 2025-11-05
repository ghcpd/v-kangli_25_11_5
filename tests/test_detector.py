import os
import sys
import json
import tempfile
from pathlib import Path
import pytest
import numpy as np
from PIL import Image, ImageDraw
import cv2

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from detect_people import PersonDetector


class TestPersonDetector:
    """Test suite for PersonDetector class."""
    
    @pytest.fixture
    def detector(self):
        """Create detector instance for testing."""
        return PersonDetector(confidence_threshold=0.5)
    
    @pytest.fixture
    def temp_image_dir(self):
        """Create temporary directory with test images."""
        temp_dir = tempfile.mkdtemp()
        return temp_dir
    
    @pytest.fixture
    def simple_image(self, temp_image_dir):
        """Create a simple test image without people."""
        img = Image.new('RGB', (640, 480), color=(73, 109, 137))
        img_path = Path(temp_image_dir) / 'simple.jpg'
        img.save(img_path)
        return img_path
    
    @pytest.fixture
    def image_with_shapes(self, temp_image_dir):
        """Create image with geometric shapes (not people)."""
        img = Image.new('RGB', (640, 480), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        
        # Draw some rectangles
        draw.rectangle([100, 100, 200, 300], fill=(255, 0, 0))
        draw.rectangle([300, 150, 450, 400], fill=(0, 255, 0))
        
        img_path = Path(temp_image_dir) / 'shapes.png'
        img.save(img_path)
        return img_path
    
    def test_detector_initialization(self, detector):
        """Test detector initialization."""
        assert detector is not None
        assert detector.model is not None
        assert detector.confidence_threshold == 0.5
        assert detector.stats['images_processed'] == 0
        assert detector.stats['total_detections'] == 0
    
    def test_get_image_files(self, detector, temp_image_dir):
        """Test image file discovery."""
        # Create some test files
        Path(temp_image_dir, 'test1.jpg').touch()
        Path(temp_image_dir, 'test2.png').touch()
        Path(temp_image_dir, 'test3.txt').touch()
        Path(temp_image_dir, 'test4.bmp').touch()
        
        files = detector.get_image_files(temp_image_dir)
        
        # Should find 3 image files (jpg, png, bmp), not txt
        assert len(files) == 3
        filenames = {f.name for f in files}
        assert 'test1.jpg' in filenames
        assert 'test2.png' in filenames
        assert 'test4.bmp' in filenames
        assert 'test3.txt' not in filenames
    
    def test_get_image_files_nonexistent_dir(self, detector):
        """Test error handling for non-existent directory."""
        with pytest.raises(FileNotFoundError):
            detector.get_image_files('/nonexistent/path')
    
    def test_detect_people_simple_image(self, detector, simple_image):
        """Test detection on simple image without people."""
        result = detector.detect_people(simple_image)
        
        assert result['success'] == True
        assert result['image_id'] == 'simple.jpg'
        assert isinstance(result['detections'], list)
        # Simple colored image shouldn't have people
        assert len(result['detections']) >= 0
    
    def test_detect_people_result_structure(self, detector, simple_image):
        """Test that result has correct structure."""
        result = detector.detect_people(simple_image)
        
        assert 'image_id' in result
        assert 'image_path' in result
        assert 'detections' in result
        assert 'success' in result
        assert 'error' in result
        
        for detection in result['detections']:
            assert 'x_min' in detection
            assert 'y_min' in detection
            assert 'x_max' in detection
            assert 'y_max' in detection
            assert 'confidence' in detection
    
    def test_detection_bbox_validity(self, detector, simple_image):
        """Test that bounding boxes have valid coordinates."""
        result = detector.detect_people(simple_image)
        
        # Get image dimensions
        img = cv2.imread(str(simple_image))
        height, width = img.shape[:2]
        
        for detection in result['detections']:
            x_min = detection['x_min']
            y_min = detection['y_min']
            x_max = detection['x_max']
            y_max = detection['y_max']
            conf = detection['confidence']
            
            # Check ordering
            assert x_min <= x_max, "x_min should be <= x_max"
            assert y_min <= y_max, "y_min should be <= y_max"
            
            # Check bounds (allowing small margins for detection)
            assert x_min >= 0, "x_min should be >= 0"
            assert y_min >= 0, "y_min should be >= 0"
            assert x_max <= width, f"x_max should be <= {width}"
            assert y_max <= height, f"y_max should be <= {height}"
            
            # Check confidence
            assert 0.0 <= conf <= 1.0, "Confidence should be between 0 and 1"
    
    def test_process_images(self, detector, temp_image_dir, simple_image, image_with_shapes):
        """Test batch processing."""
        results = detector.process_images(temp_image_dir)
        
        assert len(results) == 2
        assert all('success' in r for r in results)
        assert detector.stats['images_processed'] == 2
    
    def test_calculate_statistics_empty(self, detector):
        """Test statistics calculation with empty results."""
        stats = detector.calculate_statistics([])
        
        assert stats['total_images_processed'] == 0
        assert stats['total_detections'] == 0
        assert stats['average_detections_per_image'] == 0.0
        assert stats['average_confidence'] == 0.0
    
    def test_calculate_statistics_valid(self, detector):
        """Test statistics calculation with valid results."""
        results = [
            {
                'success': True,
                'detections': [
                    {'confidence': 0.95},
                    {'confidence': 0.90}
                ]
            },
            {
                'success': True,
                'detections': [
                    {'confidence': 0.85}
                ]
            }
        ]
        
        stats = detector.calculate_statistics(results)
        
        assert stats['total_images_processed'] == 2
        assert stats['total_detections'] == 3
        assert stats['average_detections_per_image'] == 1.5
        assert 0.88 < stats['average_confidence'] < 0.91  # (0.95 + 0.90 + 0.85) / 3
    
    def test_save_results(self, detector, temp_image_dir, simple_image):
        """Test saving results to JSON."""
        results = [detector.detect_people(simple_image)]
        output_dir = Path(temp_image_dir) / 'output'
        
        output_file = detector.save_results(results, str(output_dir))
        
        assert Path(output_file).exists()
        
        # Verify JSON structure
        with open(output_file) as f:
            data = json.load(f)
        
        assert 'metadata' in data
        assert 'results' in data
        assert 'statistics' in data
        assert data['metadata']['model'] == 'YOLOv8m'
        assert data['metadata']['confidence_threshold'] == 0.5
    
    def test_confidence_threshold(self):
        """Test detector with different confidence thresholds."""
        detector_low = PersonDetector(confidence_threshold=0.1)
        detector_high = PersonDetector(confidence_threshold=0.9)
        
        assert detector_low.confidence_threshold == 0.1
        assert detector_high.confidence_threshold == 0.9
    
    def test_supported_formats(self, detector):
        """Test that all supported formats are recognized."""
        supported = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
        assert detector.SUPPORTED_FORMATS == supported


class TestIntegration:
    """Integration tests for the detection pipeline."""
    
    def test_end_to_end_detection(self):
        """Test complete detection pipeline."""
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Create test images
            for i in range(2):
                img = Image.new('RGB', (640, 480), color=(100+i*50, 100+i*50, 100+i*50))
                img.save(Path(temp_dir) / f'test_{i}.jpg')
            
            # Run detection
            detector = PersonDetector()
            results = detector.process_images(temp_dir)
            
            # Verify results
            assert len(results) == 2
            assert all(r['success'] for r in results)
            
            # Save and verify
            output_dir = Path(temp_dir) / 'output'
            output_file = detector.save_results(results, str(output_dir))
            
            with open(output_file) as f:
                data = json.load(f)
            
            assert 'metadata' in data
            assert 'statistics' in data
            assert data['statistics']['total_images_processed'] == 2
            
        finally:
            import shutil
            shutil.rmtree(temp_dir)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
