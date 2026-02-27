"""Quantum-inspired anomaly detection using advanced algorithms."""

import numpy as np
from sklearn.preprocessing import StandardScaler
from typing import Tuple, Dict
import logging

logger = logging.getLogger(__name__)


class QuantumInspiredAnomalyDetector:
    """
    Quantum-inspired anomaly detection using:
    - Quantum amplitude amplification concepts
    - Superposition-inspired feature weighting
    - Entanglement-based correlation detection
    """
    
    def __init__(self, n_qubits: int = 8):
        """
        Initialize quantum-inspired detector.
        
        Args:
            n_qubits: Number of quantum-inspired dimensions
        """
        self.n_qubits = n_qubits
        self.scaler = StandardScaler()
        self.quantum_weights = None
        self.entanglement_matrix = None
        self.is_fitted = False
    
    def _initialize_quantum_state(self, n_features: int):
        """Initialize quantum-inspired state vectors."""
        # Quantum amplitude initialization (uniform superposition)
        self.quantum_weights = np.ones(n_features) / np.sqrt(n_features)
        
        # Entanglement matrix (feature correlations)
        self.entanglement_matrix = np.eye(n_features)
    
    def _quantum_amplitude_amplification(self, features: np.ndarray) -> np.ndarray:
        """
        Apply quantum amplitude amplification to enhance anomaly signals.
        
        Inspired by Grover's algorithm for amplitude amplification.
        """
        # Normalize features
        normalized = self.scaler.transform(features)
        
        # Apply quantum-inspired transformation
        amplified = normalized * self.quantum_weights
        
        # Amplitude amplification iterations
        for _ in range(3):  # Grover iterations
            mean = np.mean(amplified, axis=0)
            amplified = 2 * mean - amplified
        
        return amplified
    
    def _detect_entanglement(self, features: np.ndarray) -> np.ndarray:
        """
        Detect quantum-inspired entanglement (feature correlations).
        
        Features that are highly correlated (entangled) may indicate
        coordinated fraud patterns.
        """
        # Calculate per-sample entanglement scores based on feature variance
        n_samples = features.shape[0]
        
        # Measure how each sample's features vary together (entanglement proxy)
        # High variance across features = high entanglement = potential anomaly
        entanglement_scores = np.var(features, axis=1)
        
        return entanglement_scores
    
    def _quantum_interference(self, features: np.ndarray) -> np.ndarray:
        """
        Apply quantum interference patterns to detect anomalies.
        
        Constructive interference amplifies anomalies,
        destructive interference suppresses normal patterns.
        """
        # Phase encoding
        phases = np.angle(features + 1j * np.roll(features, 1, axis=1))
        
        # Interference pattern
        interference = np.abs(np.fft.fft(phases, axis=1))
        
        # Anomaly score from interference
        anomaly_scores = np.max(interference, axis=1)
        
        return anomaly_scores
    
    def _quantum_tunneling_score(self, features: np.ndarray) -> np.ndarray:
        """
        Calculate quantum tunneling probability for anomaly detection.
        
        Anomalies can "tunnel" through normal data barriers.
        """
        # Calculate distance from mean (barrier height)
        mean = np.mean(features, axis=0)
        distances = np.linalg.norm(features - mean, axis=1)
        
        # Quantum tunneling probability (exponential decay)
        tunneling_prob = np.exp(-distances / np.std(distances))
        
        # Invert: low tunneling = high anomaly
        anomaly_scores = 1 - tunneling_prob
        
        return anomaly_scores
    
    def fit(self, features: np.ndarray):
        """
        Fit quantum-inspired detector to training data.
        
        Args:
            features: Training feature matrix
        """
        logger.info(f"Training quantum-inspired detector on {len(features)} samples")
        
        # Fit scaler
        self.scaler.fit(features)
        
        # Initialize quantum state
        self._initialize_quantum_state(features.shape[1])
        
        # Learn entanglement patterns
        normalized = self.scaler.transform(features)
        self.entanglement_matrix = np.corrcoef(normalized.T)
        
        # Optimize quantum weights based on variance
        variances = np.var(normalized, axis=0)
        self.quantum_weights = variances / np.sum(variances)
        
        self.is_fitted = True
        logger.info("Quantum-inspired detector trained successfully")
        
        return self
    
    def predict(self, features: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Detect anomalies using quantum-inspired methods.
        
        Args:
            features: Feature matrix to analyze
        
        Returns:
            anomaly_scores: Quantum anomaly scores (0-1)
            quantum_metrics: Additional quantum metrics
        """
        if not self.is_fitted:
            raise ValueError("Detector must be fitted before prediction")
        
        # Quantum amplitude amplification
        amplified = self._quantum_amplitude_amplification(features)
        amplitude_scores = np.linalg.norm(amplified, axis=1)
        
        # Quantum entanglement detection
        entanglement_scores = self._detect_entanglement(features)
        
        # Quantum interference patterns
        interference_scores = self._quantum_interference(features)
        
        # Quantum tunneling probability
        tunneling_scores = self._quantum_tunneling_score(features)
        
        # Ensemble quantum scores (weighted combination)
        quantum_scores = (
            0.3 * self._normalize(amplitude_scores) +
            0.2 * self._normalize(entanglement_scores) +
            0.3 * self._normalize(interference_scores) +
            0.2 * self._normalize(tunneling_scores)
        )
        
        # Quantum metrics for explainability
        quantum_metrics = {
            'amplitude_contribution': 0.3,
            'entanglement_contribution': 0.2,
            'interference_contribution': 0.3,
            'tunneling_contribution': 0.2,
            'quantum_coherence': np.mean(quantum_scores),
            'quantum_fidelity': 1 - np.std(quantum_scores)
        }
        
        logger.info(f"Quantum detection complete: {len(features)} samples analyzed")
        
        return quantum_scores, quantum_metrics
    
    def _normalize(self, scores: np.ndarray) -> np.ndarray:
        """Normalize scores to 0-1 range."""
        min_score = np.min(scores)
        max_score = np.max(scores)
        if max_score - min_score == 0:
            return np.zeros_like(scores)
        return (scores - min_score) / (max_score - min_score)
    
    def explain_quantum_detection(self, idx: int, features: np.ndarray) -> Dict:
        """
        Explain quantum detection for a specific sample.
        
        Args:
            idx: Sample index
            features: Feature matrix
        
        Returns:
            Explanation dictionary
        """
        sample = features[idx:idx+1]
        
        # Calculate individual quantum components
        amplified = self._quantum_amplitude_amplification(sample)
        amplitude_score = np.linalg.norm(amplified)
        
        entanglement_scores = self._detect_entanglement(features)
        entanglement_score = entanglement_scores[idx]
        
        interference_scores = self._quantum_interference(sample)
        interference_score = interference_scores[0]
        
        tunneling_scores = self._quantum_tunneling_score(sample)
        tunneling_score = tunneling_scores[0]
        
        return {
            'quantum_amplitude': float(amplitude_score),
            'quantum_entanglement': float(entanglement_score),
            'quantum_interference': float(interference_score),
            'quantum_tunneling': float(tunneling_score),
            'interpretation': self._interpret_quantum_scores(
                amplitude_score, entanglement_score, 
                interference_score, tunneling_score
            )
        }
    
    def _interpret_quantum_scores(self, amp: float, ent: float, 
                                   inter: float, tun: float) -> str:
        """Generate human-readable interpretation of quantum scores."""
        interpretations = []
        
        if amp > 0.7:
            interpretations.append("High quantum amplitude indicates strong deviation from normal patterns")
        
        if ent > 0.7:
            interpretations.append("Strong feature entanglement suggests coordinated anomaly")
        
        if inter > 0.7:
            interpretations.append("Quantum interference pattern detected unusual behavior")
        
        if tun > 0.7:
            interpretations.append("High tunneling probability indicates barrier penetration (anomaly)")
        
        if not interpretations:
            return "Quantum analysis shows normal behavior patterns"
        
        return " | ".join(interpretations)


class HybridQuantumClassicalDetector:
    """
    Hybrid detector combining quantum-inspired and classical methods.
    
    Provides best-of-both-worlds approach for maximum accuracy.
    """
    
    def __init__(self):
        self.quantum_detector = QuantumInspiredAnomalyDetector()
        self.classical_threshold = 0.5
        self.quantum_weight = 0.4
        self.classical_weight = 0.6
    
    def fit(self, features: np.ndarray, classical_scores: np.ndarray):
        """
        Fit hybrid detector.
        
        Args:
            features: Feature matrix
            classical_scores: Scores from classical ML models
        """
        self.quantum_detector.fit(features)
        return self
    
    def predict(self, features: np.ndarray, 
                classical_scores: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        Hybrid quantum-classical prediction.
        
        Args:
            features: Feature matrix
            classical_scores: Classical ML anomaly scores
        
        Returns:
            hybrid_scores: Combined anomaly scores
            metrics: Detection metrics
        """
        # Get quantum scores
        quantum_scores, quantum_metrics = self.quantum_detector.predict(features)
        
        # Combine quantum and classical
        hybrid_scores = (
            self.quantum_weight * quantum_scores +
            self.classical_weight * classical_scores
        )
        
        metrics = {
            'quantum_contribution': self.quantum_weight,
            'classical_contribution': self.classical_weight,
            'quantum_metrics': quantum_metrics,
            'hybrid_coherence': np.corrcoef(quantum_scores, classical_scores)[0, 1]
        }
        
        return hybrid_scores, metrics
