# ============================================================
# YOLOv10 + TCN Airborne Threat Detection System
# PowerShell Startup Script
# ============================================================

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "YOLOv10 + TCN Airborne Threat Detection System" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1

Write-Host ""
Write-Host "Starting Flask server..." -ForegroundColor Yellow
Write-Host "The application will be available at: http://localhost:5000" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

python app.py
