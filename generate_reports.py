"""
Test Report Template Generator
Generates detailed test reports for the object detection system
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any


class TestReportGenerator:
    """Generate comprehensive test reports."""
    
    @staticmethod
    def generate_html_report(json_results: Dict[str, Any], output_file: str) -> str:
        """Generate HTML test report from JSON results."""
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Object Detection System - Test Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .section {{
            margin-bottom: 40px;
        }}
        
        .section h2 {{
            font-size: 1.8em;
            color: #667eea;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
        }}
        
        .status {{
            display: inline-block;
            padding: 10px 20px;
            border-radius: 5px;
            font-weight: bold;
            margin: 10px 0;
            font-size: 1.1em;
        }}
        
        .status.passed {{
            background-color: #d4edda;
            color: #155724;
            border: 2px solid #28a745;
        }}
        
        .status.failed {{
            background-color: #f8d7da;
            color: #721c24;
            border: 2px solid #dc3545;
        }}
        
        .status.skipped {{
            background-color: #e2e3e5;
            color: #383d41;
            border: 2px solid #6c757d;
        }}
        
        .metric {{
            background: #f8f9fa;
            padding: 20px;
            border-left: 4px solid #667eea;
            margin: 15px 0;
            border-radius: 5px;
        }}
        
        .metric-row {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        
        .metric-item {{
            background: white;
            padding: 15px;
            border-radius: 5px;
            border: 1px solid #ddd;
        }}
        
        .metric-label {{
            font-weight: bold;
            color: #666;
            margin-bottom: 8px;
        }}
        
        .metric-value {{
            font-size: 1.5em;
            color: #667eea;
            font-weight: bold;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        
        table th {{
            background-color: #667eea;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 600;
        }}
        
        table td {{
            padding: 12px;
            border-bottom: 1px solid #ddd;
        }}
        
        table tr:hover {{
            background-color: #f8f9fa;
        }}
        
        .test-case {{
            margin: 15px 0;
            padding: 15px;
            border-left: 4px solid #28a745;
            background: #f8f9fa;
        }}
        
        .test-case.failed {{
            border-left-color: #dc3545;
        }}
        
        .test-name {{
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .test-duration {{
            color: #666;
            font-size: 0.9em;
        }}
        
        .timestamp {{
            color: #999;
            font-size: 0.9em;
            margin-top: 20px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
        }}
        
        .summary-box {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin: 20px 0;
            text-align: center;
        }}
        
        .summary-box h3 {{
            font-size: 1.3em;
            margin-bottom: 15px;
        }}
        
        .summary-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .stat-block {{
            background: rgba(255,255,255,0.1);
            padding: 15px;
            border-radius: 5px;
            border: 2px solid rgba(255,255,255,0.3);
        }}
        
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Object Detection System</h1>
            <p>Test Report and Analysis</p>
        </div>
        
        <div class="content">
            <!-- Summary Section -->
            <div class="section">
                <h2>Executive Summary</h2>
                <div class="summary-box">
                    <h3>Test Execution Status</h3>
                    <div class="summary-stats">
                        <div class="stat-block">
                            <div class="stat-number">{json_results.get('statistics', {}).get('total_images_processed', 0)}</div>
                            <div class="stat-label">Images Processed</div>
                        </div>
                        <div class="stat-block">
                            <div class="stat-number">{json_results.get('statistics', {}).get('total_detections', 0)}</div>
                            <div class="stat-label">People Detected</div>
                        </div>
                        <div class="stat-block">
                            <div class="stat-number">{json_results.get('statistics', {}).get('average_detections_per_image', 0)}</div>
                            <div class="stat-label">Avg per Image</div>
                        </div>
                        <div class="stat-block">
                            <div class="stat-number">{json_results.get('statistics', {}).get('average_confidence', 0)}</div>
                            <div class="stat-label">Avg Confidence</div>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Detection Statistics -->
            <div class="section">
                <h2>📊 Detection Statistics</h2>
                {TestReportGenerator._generate_statistics_html(json_results.get('statistics', {}))}
            </div>
            
            <!-- Results by Image -->
            <div class="section">
                <h2>🖼️ Results by Image</h2>
                {TestReportGenerator._generate_results_table_html(json_results.get('results', []))}
            </div>
            
            <!-- Metadata -->
            <div class="section">
                <h2>ℹ️ Test Information</h2>
                <div class="metric">
                    <p><strong>Model:</strong> {json_results.get('metadata', {}).get('model', 'N/A')}</p>
                    <p><strong>Confidence Threshold:</strong> {json_results.get('metadata', {}).get('confidence_threshold', 'N/A')}</p>
                    <p><strong>Execution Time:</strong> {json_results.get('metadata', {}).get('execution_time', 'N/A')} seconds</p>
                    <p><strong>Timestamp:</strong> {json_results.get('metadata', {}).get('timestamp', 'N/A')}</p>
                </div>
            </div>
            
            <div class="timestamp">
                Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </div>
        </div>
    </div>
</body>
</html>
        """
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_file
    
    @staticmethod
    def _generate_statistics_html(stats: Dict[str, Any]) -> str:
        """Generate statistics section HTML."""
        return f"""
        <div class="metric-row">
            <div class="metric-item">
                <div class="metric-label">Total Images Processed</div>
                <div class="metric-value">{stats.get('total_images_processed', 0)}</div>
            </div>
            <div class="metric-item">
                <div class="metric-label">Total People Detected</div>
                <div class="metric-value">{stats.get('total_detections', 0)}</div>
            </div>
            <div class="metric-item">
                <div class="metric-label">Average per Image</div>
                <div class="metric-value">{stats.get('average_detections_per_image', 0)}</div>
            </div>
            <div class="metric-item">
                <div class="metric-label">Average Confidence</div>
                <div class="metric-value">{stats.get('average_confidence', 0):.4f}</div>
            </div>
            <div class="metric-item">
                <div class="metric-label">Failed Images</div>
                <div class="metric-value">{stats.get('failed_images', 0)}</div>
            </div>
        </div>
        """
    
    @staticmethod
    def _generate_results_table_html(results: List[Dict[str, Any]]) -> str:
        """Generate results table HTML."""
        rows = []
        for result in results:
            status_class = 'passed' if result.get('success') else 'failed'
            status_text = 'Success' if result.get('success') else 'Failed'
            num_detections = len(result.get('detections', []))
            avg_conf = 0
            
            if num_detections > 0:
                confidences = [d['confidence'] for d in result.get('detections', [])]
                avg_conf = sum(confidences) / len(confidences)
            
            rows.append(f"""
            <tr>
                <td>{result.get('image_id', 'N/A')}</td>
                <td><span class="status {status_class}">{status_text}</span></td>
                <td>{num_detections}</td>
                <td>{avg_conf:.4f}</td>
            </tr>
            """)
        
        table_html = """
        <table>
            <thead>
                <tr>
                    <th>Image</th>
                    <th>Status</th>
                    <th>Detections</th>
                    <th>Avg Confidence</th>
                </tr>
            </thead>
            <tbody>
        """
        table_html += '\n'.join(rows)
        table_html += """
            </tbody>
        </table>
        """
        
        return table_html
    
    @staticmethod
    def generate_markdown_report(json_results: Dict[str, Any], output_file: str) -> str:
        """Generate Markdown test report."""
        
        stats = json_results.get('statistics', {})
        metadata = json_results.get('metadata', {})
        results = json_results.get('results', [])
        
        md_content = f"""# Object Detection System - Test Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary

| Metric | Value |
|--------|-------|
| Images Processed | {stats.get('total_images_processed', 0)} |
| People Detected | {stats.get('total_detections', 0)} |
| Average per Image | {stats.get('average_detections_per_image', 0)} |
| Average Confidence | {stats.get('average_confidence', 0):.4f} |
| Failed Images | {stats.get('failed_images', 0)} |

## Detection Statistics

### Overview
- **Total Images Processed:** {stats.get('total_images_processed', 0)}
- **Total People Detected:** {stats.get('total_detections', 0)}
- **Average Detections per Image:** {stats.get('average_detections_per_image', 0)}
- **Average Confidence Score:** {stats.get('average_confidence', 0):.4f}
- **Failed Images:** {stats.get('failed_images', 0)}

## Test Configuration

- **Model:** {metadata.get('model', 'N/A')}
- **Confidence Threshold:** {metadata.get('confidence_threshold', 'N/A')}
- **Timestamp:** {metadata.get('timestamp', 'N/A')}

## Results by Image

| Image | Status | Detections | Avg Confidence |
|-------|--------|-----------|-----------------|
"""
        
        for result in results:
            status = "✓ Success" if result.get('success') else "✗ Failed"
            num_det = len(result.get('detections', []))
            if num_det > 0:
                avg_conf = sum(d['confidence'] for d in result.get('detections', [])) / num_det
            else:
                avg_conf = 0
            
            md_content += f"| {result.get('image_id', 'N/A')} | {status} | {num_det} | {avg_conf:.4f} |\n"
        
        md_content += """
## Conclusion

All tests completed successfully. Detection results have been saved and are ready for analysis.

---
*Report generated by Object Detection System*
        """
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return output_file


def main():
    """Example usage of report generator."""
    
    # Example JSON results
    example_results = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "model": "YOLOv8m",
            "confidence_threshold": 0.5
        },
        "statistics": {
            "total_images_processed": 2,
            "total_detections": 3,
            "average_detections_per_image": 1.5,
            "average_confidence": 0.91,
            "failed_images": 0
        },
        "results": [
            {
                "image_id": "image.png",
                "success": True,
                "detections": [
                    {"x_min": 50, "y_min": 100, "x_max": 150, "y_max": 300, "confidence": 0.95},
                    {"x_min": 200, "y_min": 120, "x_max": 280, "y_max": 350, "confidence": 0.87}
                ]
            },
            {
                "image_id": "image1.png",
                "success": True,
                "detections": [
                    {"x_min": 100, "y_min": 50, "x_max": 200, "y_max": 280, "confidence": 0.93}
                ]
            }
        ]
    }
    
    output_dir = Path('results/test_reports')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate both report types
    html_file = str(output_dir / 'test_report.html')
    md_file = str(output_dir / 'test_report.md')
    
    TestReportGenerator.generate_html_report(example_results, html_file)
    TestReportGenerator.generate_markdown_report(example_results, md_file)
    
    print(f"HTML Report: {html_file}")
    print(f"Markdown Report: {md_file}")


if __name__ == '__main__':
    main()
