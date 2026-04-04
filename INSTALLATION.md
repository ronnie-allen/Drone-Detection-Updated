# Installation Guide - YOLOv10 + TCN Airborne Threat Detection

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Virtual environment (`.venv` already created)

## Step-by-Step Installation

### 1. Activate Virtual Environment

**PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Command Prompt:**

```cmd
.venv\Scripts\activate.bat
```

### 2. Upgrade pip (Recommended)

```powershell
python -m pip install --upgrade pip
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

This will install:

- Flask 3.0.0 (web framework)
- Ultralytics 8.1.0 (YOLOv10)
- PyTorch 2.1.0 (deep learning)
- OpenCV 4.8.1.78 (video processing)
- NumPy 1.24.3 (numerical computing)
- Pillow 10.1.0 (image processing)
- Werkzeug 3.0.1 (Flask utilities)

**Note**: PyTorch installation may take 5-10 minutes as it's a large package (~2GB).

### 4. Verify Installation

```powershell
python -c "import flask, ultralytics, torch, cv2; print('All dependencies installed successfully!')"
```

### 5. Run the Application

```powershell
python app.py
```

Or use the startup scripts:

```powershell
.\start.ps1
```

### 6. Access the Application

Open your browser and navigate to: **http://localhost:5000**

## Troubleshooting

### Issue: PyTorch installation fails

**Solution**: Install PyTorch separately first:

```powershell
pip install torch==2.1.0 torchvision==0.16.0 --index-url https://download.pytorch.org/whl/cu118
```

### Issue: OpenCV import error

**Solution**: Reinstall opencv-python:

```powershell
pip uninstall opencv-python
pip install opencv-python==4.8.1.78
```

### Issue: Virtual environment not activating

**Solution**: Ensure execution policy allows scripts:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: Port 5000 already in use

**Solution**: Change the port in `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

## System Requirements

**Minimum:**

- RAM: 8GB
- Storage: 5GB free space
- CPU: Multi-core processor

**Recommended (for GPU acceleration):**

- RAM: 16GB
- Storage: 10GB free space
- GPU: NVIDIA GPU with 4GB+ VRAM
- CUDA: 11.8 or higher

## Next Steps

After installation:

1. Upload a test video through the web interface
2. Verify processing completes successfully
3. Review detection accuracy on the results page

For support, contact: shreyas.qriocity@gmail.com
