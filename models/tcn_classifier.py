"""
Temporal Convolutional Network (TCN) for Threat Classification
Analyzes detection sequences to classify as Threat or Non-Threat
"""
import torch
import torch.nn as nn
import numpy as np


class TemporalBlock(nn.Module):
    """Single temporal block with dilated convolutions"""
    
    def __init__(self, in_channels, out_channels, kernel_size, dilation):
        super(TemporalBlock, self).__init__()
        
        padding = (kernel_size - 1) * dilation
        
        self.conv1 = nn.Conv1d(
            in_channels, out_channels, kernel_size,
            padding=padding, dilation=dilation
        )
        self.relu1 = nn.ReLU()
        self.dropout1 = nn.Dropout(0.2)
        
        self.conv2 = nn.Conv1d(
            out_channels, out_channels, kernel_size,
            padding=padding, dilation=dilation
        )
        self.relu2 = nn.ReLU()
        self.dropout2 = nn.Dropout(0.2)
        
        # Residual connection
        self.downsample = nn.Conv1d(in_channels, out_channels, 1) if in_channels != out_channels else None
        self.relu = nn.ReLU()
        
    def forward(self, x):
        out = self.conv1(x)
        out = self.relu1(out)
        out = self.dropout1(out)
        
        out = self.conv2(out)
        out = self.relu2(out)
        out = self.dropout2(out)
        
        # Residual connection
        res = x if self.downsample is None else self.downsample(x)
        
        # Crop to match dimensions
        if out.size(2) != res.size(2):
            out = out[:, :, :res.size(2)]
            
        return self.relu(out + res)


class TCNClassifier(nn.Module):
    """Temporal Convolutional Network for airborne threat classification"""
    
    def __init__(self, input_size=5, num_channels=[32, 64, 128], kernel_size=3, dropout=0.2):
        """
        Initialize TCN
        
        Args:
            input_size: Number of input features per timestep
            num_channels: List of channel sizes for each TCN layer
            kernel_size: Kernel size for temporal convolutions
            dropout: Dropout rate
        """
        super(TCNClassifier, self).__init__()
        
        layers = []
        num_levels = len(num_channels)
        
        for i in range(num_levels):
            dilation = 2 ** i
            in_channels = input_size if i == 0 else num_channels[i-1]
            out_channels = num_channels[i]
            
            layers.append(
                TemporalBlock(in_channels, out_channels, kernel_size, dilation)
            )
            
        self.tcn = nn.Sequential(*layers)
        
        # Classification head
        self.fc = nn.Linear(num_channels[-1], 1)
        self.sigmoid = nn.Sigmoid()
        
    def forward(self, x):
        """
        Forward pass
        
        Args:
            x: Input tensor of shape (batch, sequence_length, features)
            
        Returns:
            output: Threat probability (batch, 1)
        """
        # Transpose for Conv1d: (batch, features, sequence_length)
        x = x.transpose(1, 2)
        
        # TCN layers
        out = self.tcn(x)
        
        # Global average pooling over time dimension
        out = torch.mean(out, dim=2)
        
        # Classification
        out = self.fc(out)
        out = self.sigmoid(out)
        
        return out


class ThreatClassifier:
    """Wrapper class for TCN-based threat classification"""
    
    def __init__(self, model_path=None, device=None):
        """
        Initialize threat classifier
        
        Args:
            model_path: Path to pre-trained TCN weights (optional)
            device: torch device (cuda/cpu)
        """
        self.device = device if device else torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = TCNClassifier().to(self.device)
        self.model.eval()
        
        if model_path:
            self.load_model(model_path)
            
    def load_model(self, model_path):
        """Load pre-trained model weights"""
        self.model.load_state_dict(torch.load(model_path, map_location=self.device))
        print(f"Loaded TCN model from {model_path}")
        
    def classify(self, temporal_sequences, threshold=0.5):
        """
        Classify temporal sequences as Threat or Non-Threat
        
        Args:
            temporal_sequences: NumPy array of shape (num_windows, window_size, features)
            threshold: Classification threshold
            
        Returns:
            predictions: List of threat classifications
            probabilities: List of threat probabilities
        """
        if len(temporal_sequences) == 0:
            return [], []
            
        # Convert to tensor
        x = torch.from_numpy(temporal_sequences).float().to(self.device)
        
        # Inference
        with torch.no_grad():
            probs = self.model(x).cpu().numpy().flatten()
            
        # Classify based on threshold
        predictions = ["Threat" if p > threshold else "Non-Threat" for p in probs]
        
        return predictions, probs.tolist()
    
    def get_simple_heuristic_classification(self, detections, frame_idx):
        """
        Simple heuristic-based classification when TCN model is not available
        
        Args:
            detections: List of detections
            frame_idx: Current frame index
            
        Returns:
            classification: "Threat" or "Non-Threat"
            probability: Threat probability
        """
        if len(detections) == 0:
            return "Non-Threat", 0.0
            
        # Heuristic: Higher confidence + larger objects = higher threat
        # BUT also prioritize specific classes
        max_conf = max([d['confidence'] for d in detections])
        
        # Check for specific high-threat classes
        high_threat_classes = ["Drone", "Missile"]
        has_high_threat = any(d['class_name'] in high_threat_classes for d in detections)
        
        # Calculate average bbox area
        avg_area = np.mean([
            (d['bbox'][2] - d['bbox'][0]) * (d['bbox'][3] - d['bbox'][1])
            for d in detections
        ])
        
        # Normalize area (assuming 640x640 input)
        normalized_area = avg_area / (640 * 640)
        
        # Threat score combining confidence, size, and class priority
        threat_score = (max_conf * 0.5) + (normalized_area * 0.2)
        if has_high_threat:
            threat_score += 0.3  # Significant boost for Drones and Missiles
            
        # Clamp threat score to [0, 1]
        threat_score = min(1.0, threat_score)
        
        # Classify
        classification = "Threat" if threat_score > 0.5 else "Non-Threat"
        
        return classification, float(threat_score)
