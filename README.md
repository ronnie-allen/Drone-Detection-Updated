# YOLOv10 + Temporal Convolution-Based Airborne Threat Detection System

Real-time vision system for detecting and classifying airborne threats in conflict zones using YOLOv10 and Temporal Convolutional Networks.

## 🎯 Features

- **YOLOv10 Object Detection**: Optimized for small airborne objects (drones, UAVs, aircraft)
- **Temporal Analysis**: TCN-based threat classification with motion consistency
- **Real-Time Processing**: 25-30 FPS video processing
- **Modern Web Interface**: Drag-and-drop upload with live progress tracking
- **Detailed Analytics**: Comprehensive detection statistics and threat timelines

## 📋 Requirements

- Python 3.8+
- CUDA-capable GPU (recommended) or CPU
- 500MB+ disk space for models and processed videos

## 🚀 Quick Start

### 1. Install Dependencies

The project uses a virtual environment named `Project-1`. Activate it and install dependencies:

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### 2. Verify Model

Ensure the YOLOv10 model is in place:

- Model: `checkpoints/best.pt` (already uploaded)

### 3. Run the Application

```powershell
python app.py
```

The application will start on `http://localhost:5000`

## 📁 Project Structure

```
Project-1/
├── app.py                      # Flask application server
├── models/
│   ├── yolo_detector.py        # YOLOv10 detection module
│   └── tcn_classifier.py       # TCN threat classification
├── utils/
│   └── video_processor.py      # Video processing utilities
├── templates/
│   ├── index.html              # Upload page
│   └── results.html            # Results page
├── static/
│   ├── css/style.css           # Modern dark theme styling
│   ├── js/main.js              # Client-side JavaScript
│   └── uploads/
│       ├── input/              # Temporary upload storage
│       └── output/             # Processed videos
├── checkpoints/
│   └── best.pt                 # YOLOv10 trained weights
└── requirements.txt            # Python dependencies
```

## 🎬 Usage

1. **Open Browser**: Navigate to `http://localhost:5000`
2. **Upload Video**: Drag and drop or click to select a video file (.mp4, .avi, .mov)
3. **Process**: Click "Process Video" and wait for analysis
4. **View Results**: See annotated video with detection statistics

## 📊 Output Details

The system provides:

- **Annotated Video**: Bounding boxes with class labels and confidence scores
- **Threat Classification**: Frame-by-frame Threat/Non-Threat status
- **Statistics**:
  - Total frames processed
  - Total detections
  - Threat vs. Non-threat frames
  - Average confidence scores
  - Threat probability distribution

## 🧠 Technical Details

### YOLOv10 Detection

- **Classes**: Drone/UAV (single class model)
- **Input Size**: 640x640
- **Confidence Threshold**: 0.25
- **Post-processing**: NMS for overlap reduction

### TCN Classification

- **Architecture**: 3-layer temporal convolution with dilated convolutions
- **Input**: 5-feature sequences (x, y, w, h, confidence)
- **Window Size**: 10 frames
- **Output**: Binary threat classification

### Heuristic Fallback

When TCN model is not available, the system uses a heuristic classifier based on:

- Detection confidence (70% weight)
- Bounding box size (30% weight)
- Threshold: 0.5 for threat classification

## 🔧 Configuration

Edit `app.py` to modify:

- `MAX_CONTENT_LENGTH`: Maximum upload file size (default: 500MB)
- `ALLOWED_EXTENSIONS`: Supported video formats
- `conf_threshold` in YOLODetector: Detection confidence threshold

## 📝 Training Information

The model was trained on the [Drone Dataset (UAV)](https://www.kaggle.com/datasets/dasmehdixtr/drone-dataset-uav) with:

- **Epochs**: 50
- **Image Size**: 640x640
- **Batch Size**: 16
- **Base Model**: YOLOv10m
- **Classes**: drone (single class)

## 🎨 Tech Stack

**Backend:**

- Flask (Python web framework)
- PyTorch (deep learning)
- Ultralytics YOLOv10
- OpenCV (video processing)
- NumPy

**Frontend:**

- HTML5
- CSS3 (custom dark theme)
- Vanilla JavaScript

## 👥 Team

- **Developer**: shreyas.qriocity@gmail.com
- **Support**: satheesh.qriocity@gmail.com
- **Client**: shaanadaniel@gmail.com

## 📅 Project Timeline

- **Start Date**: January 13, 2026
- **Deadline**: January 13, 2026
- **Status**: ✅ Inference System Complete

## 🔍 Troubleshooting

**Model Not Found Error:**

```
Ensure checkpoints/best.pt exists in the project directory
```

**CUDA Out of Memory:**

```
Reduce batch size or use CPU mode (automatic fallback)
```

**Video Upload Failed:**

```
Check file size (<500MB) and format (mp4/avi/mov)
```

## 📄 License

Proprietary - Qriocity Project

---

**For support, contact**: shreyas.qriocity@gmail.com
