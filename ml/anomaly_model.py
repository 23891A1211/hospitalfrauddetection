"""Anomaly detection models for fraud detection."""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from typing import Tuple, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Multi-model anomaly detection engine."""
    
    def __init__(self, contamination: float = 0.1):
        """
        Initialize anomaly detectors.
        
        Args:
            contamination: Expected proportion of anomalies (0.1 = 10%)
        """
        self.contamination = contamination
        self.scaler = StandardScaler()
        self.isolation_forest = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        self.lof = LocalOutlierFactor(
            contamination=contamination,
            novelty=True,
            n_neighbors=20
        )
        self.is_fitted = False
        self.feature_names = []
    
    def fit(self, features: pd.DataFrame):
        """Train anomaly detection models."""
        logger.info(f"Training anomaly models on {len(features)} samples")
        
        self.feature_names = features.columns.tolist()
        X = self.scaler.fit_transform(features)
        
        # Train models
        self.isolation_forest.fit(X)
        self.lof.fit(X)
        
        self.is_fitted = True
        logger.info("Anomaly models trained successfully")
        
        return self
    
    def predict(self, features: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect anomalies in new data.
        
        Returns:
            anomaly_scores: Normalized scores (0-1, higher = more anomalous)
            anomaly_flags: Binary flags (True = anomaly)
        """
        if not self.is_fitted:
            raise ValueError("Models must be fitted before prediction")
        
        X = self.scaler.transform(features)
        
        # Isolation Forest scores (convert to 0-1 range)
        if_scores = self.isolation_forest.score_samples(X)
        if_scores_norm = self._normalize_scores(if_scores)
        
        # LOF scores
        lof_scores = self.lof.score_samples(X)
        lof_scores_norm = self._normalize_scores(lof_scores)
        
        # Statistical Z-scores
        z_scores = self._compute_z_scores(features)
        z_scores_norm = self._normalize_scores(z_scores)
        
        # Ensemble: weighted average
        anomaly_scores = (
            0.5 * if_scores_norm +
            0.3 * lof_scores_norm +
            0.2 * z_scores_norm
        )
        
        # Flag anomalies above threshold
        threshold = np.percentile(anomaly_scores, (1 - self.contamination) * 100)
        anomaly_flags = anomaly_scores > threshold
        
        logger.info(f"Detected {anomaly_flags.sum()} anomalies out of {len(features)} samples")
        
        return anomaly_scores, anomaly_flags
    
    def _normalize_scores(self, scores: np.ndarray) -> np.ndarray:
        """Normalize scores to 0-1 range (higher = more anomalous)."""
        # Invert if needed (some models use negative scores for anomalies)
        if scores.mean() < 0:
            scores = -scores
        
        min_score = scores.min()
        max_score = scores.max()
        
        if max_score - min_score == 0:
            return np.zeros_like(scores)
        
        normalized = (scores - min_score) / (max_score - min_score)
        return normalized
    
    def _compute_z_scores(self, features: pd.DataFrame) -> np.ndarray:
        """Compute statistical Z-scores for key features."""
        # Focus on amount-based features
        amount_cols = [col for col in features.columns if 'amount' in col.lower() or 'cost' in col.lower()]
        
        if not amount_cols:
            return np.zeros(len(features))
        
        z_scores_list = []
        for col in amount_cols:
            mean = features[col].mean()
            std = features[col].std()
            if std > 0:
                z = np.abs((features[col] - mean) / std)
                z_scores_list.append(z)
        
        if z_scores_list:
            return np.max(z_scores_list, axis=0)
        return np.zeros(len(features))
    
    def explain_anomaly(self, features: pd.DataFrame, idx: int) -> Dict[str, float]:
        """
        Explain why a specific sample is anomalous.
        
        Returns:
            Dictionary of feature contributions to anomaly score
        """
        if not self.is_fitted:
            raise ValueError("Models must be fitted before explanation")
        
        sample = features.iloc[idx:idx+1]
        
        # Compute feature deviations from mean
        explanations = {}
        for col in features.columns:
            mean = features[col].mean()
            std = features[col].std()
            if std > 0:
                z_score = abs((sample[col].values[0] - mean) / std)
                explanations[col] = float(z_score)
        
        # Sort by importance
        explanations = dict(sorted(explanations.items(), key=lambda x: x[1], reverse=True))
        
        return explanations
