"""
YOLOv10 Detector Module
Handles object detection for airborne threats using trained YOLOv10 model
Fixes applied:
  #1  - Relative model path (no hardcoded Windows path)
  #3  - Auto-detect class names from loaded model
  #4  - Force webm codec for browser compatibility
  #9  - Remove cv2.destroyAllWindows() on headless
  #21 - Remove duplicate comment
"""
import torch
import numpy as np
from ultralytics import YOLO
import cv2
from pathlib import Path


class YOLODetector:
    def __init__(self, model_path="checkpoints/best.pt", conf_threshold=0.25):
        self.model_path = Path(model_path)
        self.conf_threshold = conf_threshold
        self.model = None
        self.class_names = []

    def load_model(self):
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found at {self.model_path}")

        print(f"Loading YOLOv10 model from {self.model_path}...")
        self.model = YOLO(str(self.model_path))

        if torch.cuda.is_available():
            print("GPU detected - Using CUDA acceleration")
            self.model.to('cuda')
        else:
            print("No GPU detected - Using CPU (slower)")

        self.class_names = list(self.model.names.values())
        print(f"Model loaded successfully! Classes: {self.class_names}")

    @torch.no_grad()
    def detect_frame(self, frame):
        if self.model is None:
            self.load_model()

        detections = []
        h, w = frame.shape[:2]

        try:
            results = self.model.predict(
                source=frame,
                conf=self.conf_threshold,
                save=False,
                verbose=False
            )

            if results and len(results) > 0:
                r = results[0]
                if r.boxes is not None and len(r.boxes) > 0:
                    for box in r.boxes:
                        bbox = box.xyxy[0].cpu().numpy()
                        x1, y1, x2, y2 = map(int, bbox)
                        conf = float(box.conf[0].cpu().numpy())
                        cls = int(box.cls[0].cpu().numpy())
                        class_name = self.model.names.get(cls, self.class_names[0] if self.class_names else "Unknown")

                        x1 = max(0, min(x1, w))
                        y1 = max(0, min(y1, h))
                        x2 = max(0, min(x2, w))
                        y2 = max(0, min(y2, h))

                        detections.append({
                            'bbox': [x1, y1, x2, y2],
                            'confidence': conf,
                            'class_id': cls,
                            'class_name': class_name
                        })

            return detections

        except AttributeError as e:
            if "'dict' object has no attribute 'shape'" in str(e):
                return self._detect_manual(frame)
            else:
                print(f"Error during detection: {e}")
                import traceback
                traceback.print_exc()
                return detections
        except Exception as e:
            print(f"Error during detection: {e}")
            import traceback
            traceback.print_exc()
            return detections

    def _detect_manual(self, frame):
        detections = []
        try:
            h_orig, w_orig = frame.shape[:2]
            target_size = 640

            img = cv2.resize(frame, (target_size, target_size))
            input_tensor = torch.from_numpy(img).permute(2, 0, 1).unsqueeze(0).float() / 255.0

            if torch.cuda.is_available():
                input_tensor = input_tensor.cuda()

            raw_results = self.model.model(input_tensor)

            if isinstance(raw_results, dict) and 'one2one' in raw_results:
                preds = raw_results['one2one'][0]
                preds = preds.permute(0, 2, 1)

                conf_mask = preds[..., 4] > self.conf_threshold
                valid_preds = preds[conf_mask]

                if len(valid_preds) > 0:
                    valid_preds = valid_preds.cpu().numpy()

                    x_c = valid_preds[:, 0]
                    y_c = valid_preds[:, 1]
                    bw = valid_preds[:, 2]
                    bh = valid_preds[:, 3]
                    conf = valid_preds[:, 4]

                    x1 = x_c - bw / 2
                    y1 = y_c - bh / 2
                    x2 = x_c + bw / 2
                    y2 = y_c + bh / 2

                    scale_x = w_orig / target_size
                    scale_y = h_orig / target_size

                    x1 *= scale_x
                    y1 *= scale_y
                    x2 *= scale_x
                    y2 *= scale_y

                    x1 = np.clip(x1, 0, w_orig)
                    y1 = np.clip(y1, 0, h_orig)
                    x2 = np.clip(x2, 0, w_orig)
                    y2 = np.clip(y2, 0, h_orig)

                    for i in range(len(valid_preds)):
                        cls_id = int(valid_preds[i, 5]) if valid_preds.shape[1] > 5 else 0
                        cls_name = self.model.names.get(cls_id, self.class_names[0] if self.class_names else "Unknown") if (hasattr(self.model, 'names') and valid_preds.shape[1] > 5) else (self.class_names[0] if self.class_names else "Unknown")
                        detections.append({
                            'bbox': [int(x1[i]), int(y1[i]), int(x2[i]), int(y2[i])],
                            'confidence': float(conf[i]),
                            'class_id': cls_id,
                            'class_name': cls_name
                        })

            return detections

        except Exception as e:
            print(f"Error during manual detection: {e}")
            return []

    def detect_video(self, video_path):
        if self.model is None:
            self.load_model()

        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video: {video_path}")

        all_detections = []
        frame_count = 0

        print(f"Processing video frames...")
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            detections = self.detect_frame(frame)
            all_detections.append(detections)
            frame_count += 1

            if frame_count % 30 == 0:
                print(f"Processed {frame_count} frames...")

        cap.release()

        print(f"Completed detection on {frame_count} frames")
        return all_detections, frame_count

    def detect_and_annotate_video(self, input_path, output_path, classifier, video_processor, job_id=None, ws_manager=None):
        """
        Single-pass detection + annotation with WebSocket progress updates.
        Fix #4: Force webm codec for browser compatibility.
        """
        if self.model is None:
            self.load_model()

        cap = cv2.VideoCapture(str(input_path))
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video: {input_path}")

        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        fourcc = cv2.VideoWriter_fourcc(*'vp09')
        output_path = Path(str(output_path).rsplit('.', 1)[0] + '.webm')

        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        if not out.isOpened():
            cap.release()
            raise RuntimeError(
                "Failed to initialize VP9 video writer. "
                "Try: pip install opencv-contrib-python --force-reinstall"
            )

        stats = {
            'total_frames': 0,
            'total_detections': 0,
            'threat_frames': 0,
            'non_threat_frames': 0,
            'avg_confidence': 0.0,
            'avg_threat_prob': 0.0,
            'categories': {name: 0 for name in self.class_names}
        }

        frame_idx = 0
        all_confidences = []
        all_threat_probs = []

        if ws_manager and job_id:
            import asyncio
            asyncio.get_event_loop().run_until_complete(
                ws_manager.send_progress(job_id, {
                    "job_id": job_id, "step": "detecting",
                    "progress": 10, "message": "Starting detection...",
                    "total_frames": total_frames
                })
            )

        print(f"Processing {total_frames} frames (single-pass)...")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            detections = self.detect_frame(frame)
            threat_status, threat_prob = classifier.get_simple_heuristic_classification(detections, frame_idx)

            annotated = video_processor.annotate_frame(frame, detections, threat_status, threat_prob)

            if annotated is None:
                annotated = frame.copy()

            if annotated.dtype != np.uint8:
                annotated = annotated.astype(np.uint8)

            if len(annotated.shape) != 3 or annotated.shape[2] != 3:
                annotated = frame.copy()

            frame_h, frame_w = annotated.shape[:2]
            if frame_h != height or frame_w != width:
                annotated = cv2.resize(annotated, (width, height))

            out.write(annotated)

            stats['total_detections'] += len(detections)
            for det in detections:
                class_name = det['class_name']
                if class_name in stats['categories']:
                    stats['categories'][class_name] += 1
                else:
                    stats['categories'][class_name] = 1

            if threat_status == "Threat":
                stats['threat_frames'] += 1
            else:
                stats['non_threat_frames'] += 1

            for det in detections:
                all_confidences.append(det['confidence'])

            all_threat_probs.append(threat_prob)
            frame_idx += 1

            if frame_idx % 30 == 0 and ws_manager and job_id:
                pct = int(frame_idx * 80 / max(total_frames, 1)) + 10
                import asyncio
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        asyncio.ensure_future(ws_manager.send_progress(job_id, {
                            "job_id": job_id, "step": "detecting",
                            "progress": pct, "message": f"Frame {frame_idx}/{total_frames}",
                            "frame_count": frame_idx, "total_frames": total_frames
                        }))
                    else:
                        loop.run_until_complete(ws_manager.send_progress(job_id, {
                            "job_id": job_id, "step": "detecting",
                            "progress": pct, "message": f"Frame {frame_idx}/{total_frames}",
                            "frame_count": frame_idx, "total_frames": total_frames
                        }))
                except Exception:
                    pass

            if frame_idx % 30 == 0:
                print(f"Processed {frame_idx}/{total_frames} frames ({frame_idx * 100 // max(total_frames, 1)}%)")

        stats['total_frames'] = frame_idx
        if all_confidences:
            stats['avg_confidence'] = float(np.mean(all_confidences))
        if all_threat_probs:
            stats['avg_threat_prob'] = float(np.mean(all_threat_probs))

        cap.release()
        out.release()

        if not Path(output_path).exists():
            raise RuntimeError(f"Output video was not created at {output_path}")

        output_size = Path(output_path).stat().st_size
        if output_size == 0:
            raise RuntimeError(f"Output video is empty (0 bytes)")

        print(f"Processing complete! Generated: {output_path}")
        print(f"Output file size: {output_size / (1024 * 1024):.2f} MB")
        return stats, str(output_path)

    def extract_temporal_features(self, all_detections, window_size=10):
        """Extract temporal features for TCN input (used when TCN model is available)."""
        temporal_sequences = []

        for i in range(len(all_detections) - window_size + 1):
            window_detections = all_detections[i:i + window_size]
            window_features = []
            for frame_detections in window_detections:
                if len(frame_detections) > 0:
                    det = frame_detections[0]
                    x1, y1, x2, y2 = det['bbox']
                    features = [
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        x2 - x1,
                        y2 - y1,
                        det['confidence']
                    ]
                else:
                    features = [0, 0, 0, 0, 0]
                window_features.append(features)
            temporal_sequences.append(window_features)

        return np.array(temporal_sequences, dtype=np.float32)
