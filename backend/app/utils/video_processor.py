"""
Video Processing Utilities
Handles video I/O, frame annotation, and output generation
"""
import cv2
import numpy as np
from pathlib import Path


class VideoProcessor:
    def __init__(self):
        self.colors = {
            'Threat': (0, 0, 255),
            'Non-Threat': (0, 255, 0)
        }

    def annotate_frame(self, frame, detections, threat_status, threat_prob):
        annotated = frame.copy()
        h, w = frame.shape[:2]

        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            confidence = det['confidence']
            class_name = det['class_name']

            color = self.colors[threat_status]

            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)

            label = f"{class_name}: {confidence:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(
                annotated,
                (x1, y1 - label_size[1] - 10),
                (x1 + label_size[0], y1),
                color,
                -1
            )

            cv2.putText(
                annotated, label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5, (255, 255, 255), 1
            )

        status_text = f"Status: {threat_status} ({threat_prob:.1%})"
        status_color = self.colors[threat_status]

        cv2.rectangle(annotated, (10, 10), (400, 60), (0, 0, 0), -1)
        cv2.rectangle(annotated, (10, 10), (400, 60), status_color, 2)

        cv2.putText(
            annotated, status_text,
            (20, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, status_color, 2
        )

        count_text = f"Detections: {len(detections)}"
        cv2.putText(
            annotated, count_text,
            (w - 200, 45),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (255, 255, 255), 2
        )

        return annotated

    def process_video(self, input_path, output_path, all_detections, threat_classifications, threat_probs):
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
            raise RuntimeError("Failed to initialize video writer")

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

        try:
            while cap.isOpened() and frame_idx < len(all_detections):
                ret, frame = cap.read()
                if not ret:
                    break

                detections = all_detections[frame_idx]
                threat_status = threat_classifications[frame_idx] if frame_idx < len(threat_classifications) else "Non-Threat"
                threat_prob = threat_probs[frame_idx] if frame_idx < len(threat_probs) else 0.0

                annotated = self.annotate_frame(frame, detections, threat_status, threat_prob)
                out.write(annotated)

                stats['total_detections'] += len(detections)
                if threat_status == "Threat":
                    stats['threat_frames'] += 1
                else:
                    stats['non_threat_frames'] += 1

                for det in detections:
                    all_confidences.append(det['confidence'])

                frame_idx += 1
        finally:
            cap.release()
            out.release()

        if all_confidences:
            stats['avg_confidence'] = float(np.mean(all_confidences))
        if threat_probs:
            stats['avg_threat_prob'] = float(np.mean(threat_probs))

        return stats

    def extract_thumbnail(self, video_path, output_path, frame_number=0):
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise RuntimeError(f"Failed to open video: {video_path}")

        try:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = cap.read()

            if not ret:
                raise RuntimeError(f"Failed to read frame {frame_number} from {video_path}")

            thumbnail = cv2.resize(frame, (320, 240))
            cv2.imwrite(str(output_path), thumbnail)
        finally:
            cap.release()
