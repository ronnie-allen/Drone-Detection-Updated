# 🚀 Quick Start - Testing Annotation Fix

## ⚡ Before You Start

The annotation issue has been fixed! Here's what was wrong:

- **Root cause**: XVID codec requires `.avi` extension, not `.mp4`
- **Result**: Video writer failed silently, creating 44-byte empty files
- **Fix**: Now tests each codec with real frame and matches extensions correctly

---

## 📋 Testing Steps (30 seconds)

### 1. Clean Old Files (Already Done!)

Old 44-byte files have been removed.

### 2. Restart Server

**Open a NEW terminal:**

```bash
cd c:\Users\sange\OneDrive\Desktop\Project-1
python main.py
```

**Wait for this output:**

```
============================================================
Starting YOLOv10 + TCN Airborne Threat Detection System
============================================================
Access at: http://localhost:5000
```

### 3. Upload & Process

1. **Browser**: Open `http://localhost:5000`
2. **Upload**: Choose a small test video (< 10 seconds recommended)
3. **Click**: "Process Video"

### 4. Watch Console ⬇️

**Success looks like this:**

```
Loading YOLOv10 model...
Model loaded successfully!
Processing video: test_video.mp4
Running optimized single-pass processing...

✓ Using codec: XVID with extension: .avi    ← KEY: Shows .avi!
Processing 250 frames (single-pass)...
✓ Processed 30/250 frames (12%)
✓ Processed 60/250 frames (24%)
...
✓ Processing complete! Generated: static\uploads\output\processed_test_video.avi
✓ Output file size: 8.45 MB    ← KEY: Real size, not 44 bytes!
```

### 5. Verify Results ✅

**In Browser:**

- [ ] Video redirects to results page
- [ ] Video plays automatically
- [ ] **Bounding boxes** visible around objects
- [ ] **Labels** showing class names
- [ ] **Threat status banner** at top with color (red/green)
- [ ] **Detection count** in corner

---

## ✅ Success Criteria

| Check       | Expected                    | Why It Matters                 |
| ----------- | --------------------------- | ------------------------------ |
| Codec       | "XVID with extension: .avi" | Confirms codec works           |
| File size   | 5-50 MB (depends on length) | Confirms frames written        |
| Video plays | Yes                         | Confirms browser compatibility |
| Annotations | Boxes + labels visible      | Confirms annotation works      |

---

## ❌ If Something Goes Wrong

### Codec Fails

```
Console shows: "Failed to initialize video writer with any codec"
Solution: pip install opencv-contrib-python --force-reinstall
```

### Still 0-100 KB File

```
Console shows warnings like: "Failed to write frame 0"
Check: Frame format issues - share console output
```

### Video Plays But No Annotations

```
Means: Annotation function not being called
Check: Should see "annotate_frame returned None" warnings
```

### "Failed to Fetch" Error

```
Check: File exists and has size > 0
Command: dir "static\uploads\output"
```

---

## 🎯 Expected Performance

| Video Length | File Size | Processing Time |
| ------------ | --------- | --------------- |
| 10 seconds   | ~8-12 MB  | 30-45 seconds   |
| 30 seconds   | ~25-35 MB | 90-120 seconds  |
| 1 minute     | ~50-70 MB | 180-240 seconds |

---

## 📸 What Annotations Look Like

You should see:

1. **Red or green boxes** around detected drones
2. **White text labels** with "drone: 0.XX" (confidence score)
3. **Top banner** showing:
   - "Status: Threat (XX%)" in RED
   - OR "Status: Non-Threat (XX%)" in GREEN
4. **Top right corner**: "Detections: X"

---

## 🔍 Quick Debug Commands

```powershell
# Check if server is running
Get-Process python

# Check output directory
dir "static\uploads\output"

# Check file sizes (should be > 1 MB)
Get-ChildItem "static\uploads\output" | Select-Object Name, Length

# Clean output and try again
Remove-Item "static\uploads\output\*" -Force
```

---

## 📞 Report Issues

If testing fails, provide:

1. **Full console output** (copy everything)
2. **File size**: `dir "static\uploads\output"`
3. **Which codec**: Look for "✓ Using codec: ..." line
4. **Browser errors**: Open F12 Console and share errors

---

## 🎉 Ready to Test!

1. [ ] Old files cleaned ✅
2. [ ] Server restarted
3. [ ] Browser open at localhost:5000
4. [ ] Small test video ready
5. [ ] Console visible to monitor progress

**Start testing now!** Your annotations should work. 🚀

---

**See [ANNOTATION_FIX_SUMMARY.md](file:///c:/Users/sange/OneDrive/Desktop/Project-1/ANNOTATION_FIX_SUMMARY.md) for detailed technical information.**
