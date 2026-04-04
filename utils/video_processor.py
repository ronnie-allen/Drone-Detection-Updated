"""
Video Processing Utilities
Handles video I/O, frame annotation, and output generation
"""
import cv2
import numpy as np
from pathlib import Path


class VideoProcessor:
    """Process videos with detection overlays"""
    
    def __init__(self):
        self.colors = {
            'Threat': (0, 0, 255),      # Red for threats
            'Non-Threat': (0, 255, 0)    # Green for non-threats
        }
        
    def annotate_frame(self, frame, detections, threat_status, threat_prob):
        """
        Annotate frame with detection boxes and threat status
        
        Args:
            frame: OpenCV BGR image
            detections: List of detection dictionaries
            threat_status: "Threat" or "Non-Threat"
            threat_prob: Threat probability (0-1)
            
        Returns:
            annotated_frame: Frame with overlays
        """
        annotated = frame.copy()
        h, w = frame.shape[:2]
        
        # Draw bounding boxes and labels
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            confidence = det['confidence']
            class_name = det['class_name']
            
            # Box color based on threat status
            color = self.colors[threat_status]
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Draw label background
            label = f"{class_name}: {confidence:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(
                annotated,
                (x1, y1 - label_size[1] - 10),
                (x1 + label_size[0], y1),
                color,
                -1
            )
            
            # Draw label text
            cv2.putText(
                annotated, label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5, (255, 255, 255), 1
            )
        
        # Draw threat status banner
        status_text = f"Status: {threat_status} ({threat_prob:.1%})"
        status_color = self.colors[threat_status]
        
        # Banner background
        cv2.rectangle(annotated, (10, 10), (400, 60), (0, 0, 0), -1)
        cv2.rectangle(annotated, (10, 10), (400, 60), status_color, 2)
        
        # Status text
        cv2.putText(
            annotated, status_text,
            (20, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, status_color, 2
        )
        
        # Draw detection count
        count_text = f"Detections: {len(detections)}"
        cv2.putText(
            annotated, count_text,
            (w - 200, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (255, 255, 255), 2
        )
        
        return annotated
    
    def process_video(self, input_path, output_path, all_detections, threat_classifications, threat_probs):
        """
        Process entire video with annotations
        
        Args:
            input_path: Path to input video
            output_path: Path to save annotated video
            all_detections: List of detections per frame
            threat_classifications: List of threat status per frame
            threat_probs: List of threat probabilities per frame
            
        Returns:
            stats: Dictionary with processing statistics
        """
        # Open input video
        cap = cv2.VideoCapture(str(input_path))
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Create output video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        
        # Statistics
        stats = {
            'total_frames': total_frames,
            'total_detections': 0,
            'threat_frames': 0,
            'non_threat_frames': 0,
            'avg_confidence': 0.0,
            'avg_threat_prob': 0.0
        }
        
        frame_idx = 0
        all_confidences = []
        
        while cap.isOpened() and frame_idx < len(all_detections):
            ret, frame = cap.read()
            if not ret:
                break
                
            # Get detections and threat status for this frame
            detections = all_detections[frame_idx]
            threat_status = threat_classifications[frame_idx] if frame_idx < len(threat_classifications) else "Non-Threat"
            threat_prob = threat_probs[frame_idx] if frame_idx < len(threat_probs) else 0.0
            
            # Annotate frame
            annotated = self.annotate_frame(frame, detections, threat_status, threat_prob)
            
            # Write to output
            out.write(annotated)
            
            # Update statistics
            stats['total_detections'] += len(detections)
            if threat_status == "Threat":
                stats['threat_frames'] += 1
            else:
                stats['non_threat_frames'] += 1
                
            # Collect confidences
            for det in detections:
                all_confidences.append(det['confidence'])
            
            frame_idx += 1
            
        # Finalize statistics
        if all_confidences:
            stats['avg_confidence'] = float(np.mean(all_confidences))
        if threat_probs:
            stats['avg_threat_prob'] = float(np.mean(threat_probs))
            
        # Release resources
        cap.release()
        out.release()
        
        return stats
    
    def extract_thumbnail(self, video_path, output_path, frame_number=0):
        """
        Extract a thumbnail from video
        
        Args:
            video_path: Path to video
            output_path: Path to save thumbnail
            frame_number: Frame to extract
        """
        cap = cv2.VideoCapture(str(video_path))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = cap.read()
        
        if ret:
            # Resize to thumbnail
            thumbnail = cv2.resize(frame, (320, 240))
            cv2.imwrite(str(output_path), thumbnail)
            
        cap.release()
