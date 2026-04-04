"""
YOLOv10 Detector Module
Handles object detection for airborne threats using trained YOLOv10 model
"""
import torch
import numpy as np
from ultralytics import YOLO
import cv2
from pathlib import Path


class YOLODetector:
    def __init__(self, model_path="checkpoints/best.pt", conf_threshold=0.25):
        """
        Initialize YOLOv10 detector
        
        Args:
            model_path: Path to trained YOLOv10 weights
            conf_threshold: Confidence threshold for detections
        """
        self.model_path = Path(model_path)
        self.conf_threshold = conf_threshold
        self.model = None
        self.class_names = ["Bird", "Drone", "Helicopter", "Missile", "Plane"]  # New classes
        self.uses_dict_output = None  # Will be detected at runtime
        
    def load_model(self):
        """Load YOLOv10 model"""
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found at {self.model_path}")
        
        print(f"Loading YOLOv10 model from {self.model_path}...")
        self.model = YOLO(str(self.model_path))
        
        # Enable GPU if available
        if torch.cuda.is_available():
            print("✓ GPU detected - Using CUDA acceleration")
            self.model.to('cuda')
        else:
            print("⚠ No GPU detected - Using CPU (slower)")
        
        print("Model loaded successfully!")
        
    @torch.no_grad()
    def detect_frame(self, frame):
        """
        Detect objects in a single frame using Ultralytics predict() API
        
        Uses the same approach as Google Colab for consistency.
        
        Args:
            frame: OpenCV BGR image
            
        Returns:
            detections: List of detection dictionaries
        """
        if self.model is None:
            self.load_model()
        
        detections = []
        h, w = frame.shape[:2]
        
        try:
            # Use the EXACT same predict() call as Google Colab
            # Pass the frame as source with save=False
            results = self.model.predict(
                source=frame,
                conf=self.conf_threshold,
                save=False,
                verbose=False
            )
            
            # Process results (same as Colab)
            if results and len(results) > 0:
                r = results[0]
                
                # Extract boxes
                if r.boxes is not None and len(r.boxes) > 0:
                    for box in r.boxes:
                        # Get bounding box coordinates (xyxy format)
                        bbox = box.xyxy[0].cpu().numpy()
                        x1, y1, x2, y2 = map(int, bbox)
                        
                        # Get confidence
                        conf = float(box.conf[0].cpu().numpy())
                        
                        # Get class
                        cls = int(box.cls[0].cpu().numpy())
                        class_name = self.model.names.get(cls, self.class_names[0])
                        
                        # Clamp to image bounds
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
                # Fallback for YOLOv10 dictionary output
                # print("⚠ Detecting dictionary output - switching to manual inference")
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
        """
        Manual inference for YOLOv10 models returning dictionary output
        Vectorized for better CPU performance
        """
        detections = []
        try:
            h_orig, w_orig = frame.shape[:2]
            target_size = 640
            
            # 1. Preprocess
            img = cv2.resize(frame, (target_size, target_size))
            input_tensor = torch.from_numpy(img).permute(2, 0, 1).unsqueeze(0).float() / 255.0
            
            if torch.cuda.is_available():
                input_tensor = input_tensor.cuda()
            
            # 2. Inference
            raw_results = self.model.model(input_tensor)
            
            # 3. Post-process
            if isinstance(raw_results, dict) and 'one2one' in raw_results:
                preds = raw_results['one2one'][0]  # Get the tensor
                
                # Permute to (batch, anchors, features) -> (1, 8400, 5)
                preds = preds.permute(0, 2, 1)
                
                # Filter by confidence
                conf_mask = preds[..., 4] > self.conf_threshold
                valid_preds = preds[conf_mask]
                
                if len(valid_preds) > 0:
                    # Move to CPU
                    valid_preds = valid_preds.cpu().numpy()
                    
                    # Vectorized post-processing
                    x_c = valid_preds[:, 0]
                    y_c = valid_preds[:, 1]
                    w = valid_preds[:, 2]
                    h = valid_preds[:, 3]
                    conf = valid_preds[:, 4]
                    
                    # Convert to xyxy
                    x1 = x_c - w/2
                    y1 = y_c - h/2
                    x2 = x_c + w/2
                    y2 = y_c + h/2
                    
                    # Scale back to original image size
                    scale_x = w_orig / target_size
                    scale_y = h_orig / target_size
                    
                    x1 *= scale_x
                    y1 *= scale_y
                    x2 *= scale_x
                    y2 *= scale_y
                    
                    # Clamp
                    x1 = np.clip(x1, 0, w_orig)
                    y1 = np.clip(y1, 0, h_orig)
                    x2 = np.clip(x2, 0, w_orig)
                    y2 = np.clip(y2, 0, h_orig)
                    
                    # Iterate to build result list (fast part)
                    for i in range(len(valid_preds)):
                        detections.append({
                            'bbox': [int(x1[i]), int(y1[i]), int(x2[i]), int(y2[i])],
                            'confidence': float(conf[i]),
                            'class_id': int(valid_preds[i, 5]) if valid_preds.shape[1] > 5 else 0, 
                            'class_name': self.model.names.get(int(valid_preds[i, 5]), self.class_names[0]) if (hasattr(self.model, 'names') and valid_preds.shape[1] > 5) else self.class_names[0]
                        })
                        
            return detections

        except Exception as e:
            print(f"Error during manual detection: {e}")
            return []
    
    
    def detect_video(self, video_path):
        """
        Detect objects across all frames in a video
        
        Args:
            video_path: Path to input video
            
        Returns:
            all_detections: List of detections per frame
            frame_count: Total number of frames
        """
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
            
            # Print progress every 30 frames
            if frame_count % 30 == 0:
                print(f"Processed {frame_count} frames...")
            
        cap.release()
        cv2.destroyAllWindows()
        
        print(f"Completed detection on {frame_count} frames")
        return all_detections, frame_count
    
    def detect_and_annotate_video(self, input_path, output_path, classifier, video_processor):
        """
        OPTIMIZED: Single-pass detection + annotation
        
        Args:
            input_path: Path to input video
            output_path: Path to save annotated video
            classifier: ThreatClassifier instance
            video_processor: VideoProcessor instance
            
        Returns:
            stats: Processing statistics
        """
        if self.model is None:
            self.load_model()
        
        # Open input video
        cap = cv2.VideoCapture(str(input_path))
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video: {input_path}")
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Create output video writer with Windows-compatible codec
        # Try multiple codecs for compatibility
        codecs_to_try = [
            ('vp09', '.webm'),  # VP9 - Great for web (Chrome/Edge/Firefox)
            ('vp80', '.webm'),  # VP8 - Good fallback for older browsers
            ('avc1', '.mp4'),   # H.264 - Standard but requires DLLs on Windows
            ('h264', '.mp4'),   # H.264 - Alternative FourCC
            ('mp4v', '.mp4'),   # MPEG-4 - Legacy, good fallback
            ('XVID', '.avi'),   # AVI container
            ('MJPG', '.avi'),   # Motion JPEG (always works)
        ]
        
        out = None
        final_output_path = None
        working_codec = None
        
        print("Testing video codecs...")
        for codec, extension in codecs_to_try:
            try:
                # Adjust output path extension for codec
                output_base = str(output_path).rsplit('.', 1)[0]
                test_output = f"{output_base}{extension}"
                
                fourcc = cv2.VideoWriter_fourcc(*codec)
                test_writer = cv2.VideoWriter(test_output, fourcc, fps, (width, height))
                
                if test_writer.isOpened():
                    print(f"✓ Codec {codec} initialized successfully with {extension}")
                    out = test_writer
                    final_output_path = test_output
                    working_codec = codec
                    break
                else:
                    test_writer.release()
                    print(f"✗ Codec {codec} failed to open")
                    
            except Exception as e:
                print(f"✗ Codec {codec} error: {e}")
                continue
        
        # Fallback: Try uncompressed AVI as last resort
        if out is None or not out.isOpened():
            print("⚠ All codecs failed, trying uncompressed AVI...")
            try:
                output_base = str(output_path).rsplit('.', 1)[0]
                test_output = f"{output_base}.avi"
                # Use -1 for uncompressed or 0 for default
                out = cv2.VideoWriter(test_output, 0, fps, (width, height))
                if out.isOpened():
                    print("✓ Using uncompressed AVI (large file size)")
                    final_output_path = test_output
                    working_codec = "uncompressed"
                else:
                    out.release()
            except Exception as e:
                print(f"✗ Uncompressed AVI also failed: {e}")
        
        if out is None or not out.isOpened():
            cap.release()
            raise RuntimeError(
                "Failed to initialize video writer with any codec. "
                "Try installing: pip install opencv-contrib-python --force-reinstall"
            )
        
        # Update output_path to the actual path being used
        output_path = Path(final_output_path)
        print(f"✓ Using codec: {working_codec} with output: {output_path}")
        
        
        
        # Statistics
        # Statistics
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
        
        print(f"Processing {total_frames} frames (single-pass)...")
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Step 1: Detect (already optimized)
            detections = self.detect_frame(frame)
            
            # Step 2: Classify threat
            threat_status, threat_prob = classifier.get_simple_heuristic_classification(detections, frame_idx)
            
            # Step 3: Annotate frame
            annotated = video_processor.annotate_frame(frame, detections, threat_status, threat_prob)
            
            # Debug: Validate annotated frame format
            if annotated is None:
                print(f"⚠ Warning: annotate_frame returned None at frame {frame_idx}")
                annotated = frame.copy()  # Use original frame as fallback
            
            # Ensure frame is in correct format for VideoWriter
            if annotated.dtype != np.uint8:
                annotated = annotated.astype(np.uint8)
            
            # Ensure BGR color space
            if len(annotated.shape) != 3 or annotated.shape[2] != 3:
                print(f"⚠ Warning: Invalid frame shape {annotated.shape} at frame {frame_idx}")
                annotated = frame.copy()
            
            # Ensure frame dimensions match VideoWriter configuration
            frame_h, frame_w = annotated.shape[:2]
            if frame_h != height or frame_w != width:
                print(f"⚠ Warning: Frame size mismatch at frame {frame_idx}. Resizing {frame_w}x{frame_h} to {width}x{height}")
                annotated = cv2.resize(annotated, (width, height))
            
            # Step 4: Write immediately (no buffering)
            # Note: cv2.VideoWriter.write() returns None, not a boolean
            if out is not None and out.isOpened():
                out.write(annotated)
            else:
                raise RuntimeError(f"Video writer closed unexpectedly at frame {frame_idx}")
            
            # Update statistics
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
            
            # Progress update
            if frame_idx % 30 == 0:
                print(f"✓ Processed {frame_idx}/{total_frames} frames ({frame_idx*100//max(total_frames,1)}%)")
        
        # Finalize statistics
        stats['total_frames'] = frame_idx
        if all_confidences:
            stats['avg_confidence'] = float(np.mean(all_confidences))
        if all_threat_probs:
            stats['avg_threat_prob'] = float(np.mean(all_threat_probs))
        
        # Release resources
        cap.release()
        if out is not None:
            out.release()
        
        # Verify output file was created
        if not Path(output_path).exists():
            raise RuntimeError(f"Output video was not created at {output_path}")
        
        output_size = Path(output_path).stat().st_size
        if output_size == 0:
            raise RuntimeError(f"Output video is empty (0 bytes)")
        
        print(f"✓ Processing complete! Generated: {output_path}")
        print(f"✓ Output file size: {output_size / (1024*1024):.2f} MB")
        return stats, str(output_path)
    
    def extract_temporal_features(self, all_detections, window_size=10):
        """
        Extract temporal features for TCN input
        
        Args:
            all_detections: List of detections per frame
            window_size: Sliding window size for temporal sequences
            
        Returns:
            temporal_sequences: NumPy array of shape (num_windows, window_size, feature_dim)
        """
        temporal_sequences = []
        
        for i in range(len(all_detections) - window_size + 1):
            window_detections = all_detections[i:i + window_size]
            
            # Extract features per frame in window
            window_features = []
            for frame_detections in window_detections:
                if len(frame_detections) > 0:
                    # Use first detection's features
                    det = frame_detections[0]
                    # Features: [x_center, y_center, width, height, confidence]
                    x1, y1, x2, y2 = det['bbox']
                    features = [
                        (x1 + x2) / 2,  # x_center
                        (y1 + y2) / 2,  # y_center
                        x2 - x1,        # width
                        y2 - y1,        # height
                        det['confidence']
                    ]
                else:
                    # No detection - use zeros
                    features = [0, 0, 0, 0, 0]
                    
                window_features.append(features)
                
            temporal_sequences.append(window_features)
            
        return np.array(temporal_sequences, dtype=np.float32)