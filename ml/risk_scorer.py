"""Risk scoring system combining ML and rule-based signals."""

import numpy as np
import pandas as pd
from typing import Tuple


class RiskScorer:
    """Calculate comprehensive risk scores for claims."""
    
    def __init__(self):
        self.weights = {
            'anomaly_score': 0.4,
            'fraud_confidence': 0.4,
            'historical_behavior': 0.2
        }
    
    def calculate_risk_scores(
        self,
        anomaly_scores: np.ndarray,
        fraud_confidences: np.ndarray,
        df: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Calculate risk scores combining multiple signals.
        
        Returns:
            risk_scores: Scores from 0-100
            risk_levels: Categories (Low/Medium/High)
        """
        # Normalize inputs to 0-1 range
        anomaly_norm = np.clip(anomaly_scores, 0, 1)
        fraud_norm = np.clip(fraud_confidences, 0, 1)
        
        # Calculate historical behavior score
        historical_scores = self._calculate_historical_scores(df)
        
        # Weighted combination
        risk_scores = (
            self.weights['anomaly_score'] * anomaly_norm +
            self.weights['fraud_confidence'] * fraud_norm +
            self.weights['historical_behavior'] * historical_scores
        )
        
        # Scale to 0-100
        risk_scores = risk_scores * 100
        
        # Categorize risk levels
        risk_levels = np.array(['Low'] * len(risk_scores), dtype=object)
        risk_levels[risk_scores >= 50] = 'Medium'
        risk_levels[risk_scores >= 75] = 'High'
        
        return risk_scores, risk_levels
    
    def _calculate_historical_scores(self, df: pd.DataFrame) -> np.ndarray:
        """Calculate risk based on historical hospital behavior."""
        scores = np.zeros(len(df))
        
        # Calculate fraud rate per hospital
        if 'hospital_id' in df.columns:
            hospital_fraud_rates = {}
            
            for hospital_id in df['hospital_id'].unique():
                hospital_claims = df[df['hospital_id'] == hospital_id]
                
                # Count high-risk claims (simplified)
                high_risk_count = len(hospital_claims[hospital_claims['claim_amount'] > hospital_claims['claim_amount'].quantile(0.9)])
                total_count = len(hospital_claims)
                
                fraud_rate = high_risk_count / total_count if total_count > 0 else 0
                hospital_fraud_rates[hospital_id] = fraud_rate
            
            # Assign scores based on hospital fraud rate
            for idx, row in df.iterrows():
                hospital_id = row['hospital_id']
                scores[idx] = hospital_fraud_rates.get(hospital_id, 0)
        
        return scores
    
    def calculate_hospital_risk_profile(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate risk profiles for all hospitals.
        
        Returns:
            DataFrame with hospital risk metrics
        """
        hospital_profiles = []
        
        for hospital_id in df['hospital_id'].unique():
            hospital_claims = df[df['hospital_id'] == hospital_id]
            
            total_claims = len(hospital_claims)
            fraud_count = len(hospital_claims[hospital_claims.get('fraud_confidence', 0) > 0.5])
            fraud_rate = fraud_count / total_claims if total_claims > 0 else 0
            
            avg_risk_score = hospital_claims.get('risk_score', pd.Series([0])).mean()
            
            risk_level = 'Low'
            if avg_risk_score >= 50:
                risk_level = 'Medium'
            if avg_risk_score >= 75:
                risk_level = 'High'
            
            hospital_profiles.append({
                'hospital_id': hospital_id,
                'total_claims': total_claims,
                'fraud_count': fraud_count,
                'fraud_rate': fraud_rate,
                'avg_risk_score': avg_risk_score,
                'risk_level': risk_level
            })
        
        return pd.DataFrame(hospital_profiles).sort_values('fraud_rate', ascending=False)
