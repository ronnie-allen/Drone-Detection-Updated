# ✅ Quick Testing Checklist

## Before Testing

### 1. **Stop Old Server**

If server is already running, close the terminal or press `Ctrl+C`

### 2. **Start Fresh Server**

```bash
python main.py
```

**Expected output:**

```
============================================================
Starting YOLOv10 + TCN Airborne Threat Detection System
============================================================
Access at: http://localhost:5000
============================================================
 * Serving Flask app 'app'
 * Debug mode: on
```

---

## Testing Steps

### Test 1: Upload Video

1. Open browser: `http://localhost:5000`
2. Click upload area or drag-and-drop a video
3. Select a **small video** (< 5 MB, < 30 seconds) for first test
4. Click **"Process Video"**

### Test 2: Monitor Console

Watch the server console for:

```
Loading YOLOv10 model from checkpoints\best.pt...
Model loaded successfully!
Processing video: your_video.mp4
Running optimized single-pass processing...
✓ Using codec: mp4v           <-- THIS IS CRITICAL
Processing 150 frames (single-pass)...
✓ Processed 30/150 frames (20%)
✓ Processed 60/150 frames (40%)
...
✓ Processing complete! Generated: static\uploads\output\processed_your_video.mp4
✓ Output file size: 1.23 MB   <-- FILE WAS CREATED
```

### Test 3: Verify Results Page

After processing completes:

- Browser should redirect to results page
- Should show statistics (frames, detections, threats)
- **Video player should show processed video** ← Main fix
- Video should have annotations (boxes, labels, threat status)

---

## Success Criteria

✅ **PASS** if you see:

- "✓ Using codec: mp4v" in console
- "✓ Output file size: X.XX MB" in console
- Video plays in browser with annotations
- No "Failed to fetch" error

❌ **FAIL** if you see:

- "Failed to initialize video writer with any codec"
- "Output video was not created"
- "Output video is empty (0 bytes)"
- "Error: Failed to fetch" in browser

---

## Quick Fixes

### If codec still fails:

```bash
pip install opencv-contrib-python --force-reinstall
```

### If video won't play in browser:

Check the file exists:

```powershell
dir "static\uploads\output"
```

Should show `processed_*.mp4` files with sizes > 0 KB

### If still having issues:

Share the **full console output** including any error messages

---

## Expected Performance

| Video Length            | Processing Time  |
| ----------------------- | ---------------- |
| 10 seconds (300 frames) | ~30-45 seconds   |
| 30 seconds (900 frames) | ~90-120 seconds  |
| 1 minute (1800 frames)  | ~180-240 seconds |

**Note**: First run is slower (model loading)

---

## File Locations

- **Input videos**: `static/uploads/input/`
- **Output videos**: `static/uploads/output/`
- **Model weights**: `checkpoints/best.pt`

You can manually check if output video was created:

```powershell
explorer "static\uploads\output"
```

---

## Browser Console Check

If video doesn't play, open browser console (F12):

1. Click **Network** tab
2. Reload results page
3. Look for request to `/static/uploads/output/processed_*.mp4`
4. Check if it returns `200 OK` or `404 Not Found`

**If 404**: Video file wasn't created (backend issue)
**If 200**: Video file exists but won't play (codec/browser compatibility)

---

## Ready to Test?

1. [ ] Server is running (`python main.py`)
2. [ ] Browser open at `localhost:5000`
3. [ ] Small test video ready
4. [ ] Console window visible to monitor output
5. [ ] Network tab open in browser (F12)

**Start testing!** 🚀
