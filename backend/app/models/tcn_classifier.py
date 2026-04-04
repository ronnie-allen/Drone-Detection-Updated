"""
Temporal Convolutional Network (TCN) for Threat Classification
Analyzes detection sequences to classify as Threat or Non-Threat
"""
import torch
import torch.nn as nn
import numpy as np


class TemporalBlock(nn.Module):
    def __init__(self, in_channels, out_channels, kernel_size, dilation):
        super(TemporalBlock, self).__init__()
        padding = (kernel_size - 1) * dilation
        self.conv1 = nn.Conv1d(in_channels, out_channels, kernel_size, padding=padding, dilation=dilation)
        self.relu1 = nn.ReLU()
        self.dropout1 = nn.Dropout(0.2)
        self.conv2 = nn.Conv1d(out_channels, out_channels, kernel_size, padding=padding, dilation=dilation)
        self.relu2 = nn.ReLU()
        self.dropout2 = nn.Dropout(0.2)
        self.downsample = nn.Conv1d(in_channels, out_channels, 1) if in_channels != out_channels else None
        self.relu = nn.ReLU()

    def forward(self, x):
        out = self.conv1(x)
        out = self.relu1(out)
        out = self.dropout1(out)
        out = self.conv2(out)
        out = self.relu2(out)
        out = self.dropout2(out)
        res = x if self.downsample is None else self.downsample(x)
        if out.size(2) != res.size(2):
            out = out[:, :, :res.size(2)]
        return self.relu(out + res)


class TCNClassifier(nn.Module):
    def __init__(self, input_size=5, num_channels=[32, 64, 128], kernel_size=3, dropout=0.2):
        super(TCNClassifier, self).__init__()
        layers = []
        num_levels = len(num_channels)
        for i in range(num_levels):
            dilation = 2 ** i
            in_channels = input_size if i == 0 else num_channels[i - 1]
            out_channels = num_channels[i]
            layers.append(TemporalBlock(in_channels, out_channels, kernel_size, dilation))
        self.tcn = nn.Sequential(*layers)
        self.fc = nn.Linear(num_channels[-1], 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        x = x.transpose(1, 2)
        out = self.tcn(x)
        out = torch.mean(out, dim=2)
        out = self.fc(out)
        out = self.sigmoid(out)
        return out


class ThreatClassifier:
    def __init__(self, model_path=None, device=None):
        self.device = device if device else torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = TCNClassifier().to(self.device)
        self.model.eval()
        self.has_trained_model = False
        if model_path and model_path.exists():
            try:
                self.model.load_state_dict(torch.load(model_path, map_location=self.device, weights_only=True))
                self.has_trained_model = True
                print(f"Loaded trained TCN model from {model_path}")
            except Exception as e:
                print(f"Warning: Could not load TCN model from {model_path}: {e}. Using heuristic fallback.")

    def classify(self, temporal_sequences, threshold=0.5):
        if len(temporal_sequences) == 0:
            return [], []
        x = torch.from_numpy(temporal_sequences).float().to(self.device)
        with torch.no_grad():
            probs = self.model(x).cpu().numpy().flatten()
        predictions = ["Threat" if p > threshold else "Non-Threat" for p in probs]
        return predictions, probs.tolist()

    def get_simple_heuristic_classification(self, detections, frame_idx):
        """
        Heuristic-based classification when TCN model is not available.
        Fix #10: Clean weight normalization (conf=0.5, area=0.3, class_bonus=0.2)
        """
        if len(detections) == 0:
            return "Non-Threat", 0.0

        max_conf = max([d['confidence'] for d in detections])

        high_threat_classes = {"Drone", "Missile"}
        has_high_threat = any(d['class_name'] in high_threat_classes for d in detections)

        avg_area = np.mean([
            (d['bbox'][2] - d['bbox'][0]) * (d['bbox'][3] - d['bbox'][1])
            for d in detections
        ])

        normalized_area = min(avg_area / (640 * 640), 1.0)

        threat_score = (max_conf * 0.5) + (normalized_area * 0.3)
        if has_high_threat:
            threat_score += 0.2

        threat_score = min(1.0, threat_score)
        classification = "Threat" if threat_score > 0.5 else "Non-Threat"

        return classification, float(threat_score)
