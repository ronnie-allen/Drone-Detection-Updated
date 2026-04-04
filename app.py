"""
Flask Application for YOLOv10 + TCN Airborne Threat Detection
Main server handling video uploads, processing, and results
"""
from flask import Flask, render_template, request, jsonify, send_from_directory, url_for
from werkzeug.utils import secure_filename
import os
from pathlib import Path
import json

from models.yolo_detector import YOLODetector
from models.tcn_classifier import ThreatClassifier
from utils.video_processor import VideoProcessor


# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['UPLOAD_FOLDER'] = 'static/uploads/input'
app.config['OUTPUT_FOLDER'] = 'static/uploads/output'
app.config['ALLOWED_EXTENSIONS'] = {'mp4', 'avi', 'mov'}

# Ensure upload directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Initialize models (lazy loading)
yolo_detector = None
tcn_classifier = None
video_processor = VideoProcessor()


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def get_yolo_detector():
    """Lazy load YOLO detector"""
    global yolo_detector
    if yolo_detector is None:
        # Use full path for robustness
        model_path = r"c:\Users\sange\OneDrive\Desktop\Drone-Detection\Project-1\flying_objects_flying_objects_v1\weights\best.pt"
        yolo_detector = YOLODetector(model_path=model_path)
        yolo_detector.load_model()
    return yolo_detector


def get_tcn_classifier():
    """Lazy load TCN classifier"""
    global tcn_classifier
    if tcn_classifier is None:
        tcn_classifier = ThreatClassifier()
    return tcn_classifier


@app.route('/')
def index():
    """Render main upload page"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_video():
    """Handle video upload and processing"""
    
    print("\n" + "="*60)
    print("UPLOAD REQUEST RECEIVED")
    print("="*60)
    
    # Check if file was uploaded
    if 'video' not in request.files:
        print("ERROR: No video file in request")
        return jsonify({'error': 'No video file provided'}), 400
    
    file = request.files['video']
    print(f"File received: {file.filename}")
    
    if file.filename == '':
        print("ERROR: Empty filename")
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        print(f"ERROR: Invalid file type: {file.filename}")
        return jsonify({'error': 'Invalid file format. Allowed: mp4, avi, mov'}), 400
    
    # Save uploaded file
    filename = secure_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(input_path)
    
    # Generate output filename
    output_filename = f"processed_{filename}"
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
    
    try:
        # Process video
        print(f"Processing video: {filename}")
        
        # OPTIMIZED: Single-pass detection + annotation
        print("Running optimized single-pass processing...")
        detector = get_yolo_detector()
        classifier = get_tcn_classifier()
        
        stats, actual_output_path = detector.detect_and_annotate_video(
            input_path, output_path,
            classifier, video_processor
        )
        
        # Extract actual filename (extension might have changed from .mp4 to .avi)
        actual_filename = os.path.basename(actual_output_path)
        
        print("Processing complete!")
        
        # Aggregate category counts
        category_counts = {}
        # Detector stats should ideally collect this during processing, but we can also handle it here
        # For now, let's assume stats includes a detections list if we modify detect_and_annotate_video
        # Or better yet, we just provide the summarized counts if we modify detector.py
        
        print("Processing complete!")
        
        # Prepare response
        result = {
            'success': True,
            'output_video': url_for('static', filename=f'uploads/output/{actual_filename}'),
            'stats': {
                'total_frames': stats['total_frames'],
                'total_detections': stats['total_detections'],
                'threat_frames': stats['threat_frames'],
                'non_threat_frames': stats['non_threat_frames'],
                'avg_confidence': round(stats['avg_confidence'], 3),
                'avg_threat_prob': round(stats['avg_threat_prob'], 3),
                'threat_percentage': round((stats['threat_frames'] / max(stats['total_frames'], 1)) * 100, 1),
                'categories': stats.get('categories', {})
            }
        }
        
        # Clean up input file (keep for debugging/review)
        # os.remove(input_path)
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error processing video: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Clean up files on error (with retry logic)
        try:
            if os.path.exists(input_path):
                import time
                time.sleep(0.5)  # Wait for file handles to release
                os.remove(input_path)
        except:
            pass  # Ignore cleanup errors
        
        try:
            if os.path.exists(output_path):
                time.sleep(0.5)
                os.remove(output_path)
        except:
            pass  # Ignore cleanup errors
            
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500


@app.route('/results')
def results():
    """Render results page"""
    return render_template('results.html')


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'models_loaded': yolo_detector is not None})


if __name__ == '__main__':
    print("=" * 60)
    print("YOLOv10 + TCN Airborne Threat Detection System")
    print("=" * 60)
    print("Starting Flask server...")
    print("Access the application at: http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
