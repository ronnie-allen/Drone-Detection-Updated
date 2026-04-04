@echo off
echo ============================================================
echo YOLOv10 + TCN Airborne Threat Detection System
echo ============================================================
echo.
echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo.
echo Starting Flask server...
echo The application will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ============================================================
echo.

python app.py

pause
