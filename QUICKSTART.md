# Quick Start Guide 🚀

## Install Dependencies (First Time Only)

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Install all packages (takes 5-10 minutes)
pip install -r requirements.txt
```

## Run the Application

### Option 1: PowerShell Script (Recommended)

```powershell
.\start.ps1
```

### Option 2: Batch Script

```cmd
start.bat
```

### Option 3: Direct Python

```powershell
python app.py
```

## Access the App

Open browser: **http://localhost:5000**

## Usage

1. **Upload** → Drag/drop video or click to browse
2. **Process** → Click "Process Video" button
3. **Results** → View annotated video + statistics

## File Formats Supported

✅ MP4  
✅ AVI  
✅ MOV  
📏 Max size: 500MB

## Troubleshooting

**Dependencies not installed?**

```powershell
pip install -r requirements.txt
```

**Port 5000 in use?**
Change port in `app.py` line 131 to `port=5001`

**Need help?**
📧 shreyas.qriocity@gmail.com

---

**Documentation:**

- Full guide: [README.md](README.md)
- Installation: [INSTALLATION.md](INSTALLATION.md)
- Technical details: Check `walkthrough.md` in artifacts
