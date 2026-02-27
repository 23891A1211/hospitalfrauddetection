"""Rule-based fraud pattern detection."""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


class FraudDetector:
    """Hybrid rule-based and ML fraud detection."""
    
    def __init__(self):
        self.fraud_patterns = []
    
    def detect_fraud(self, df: pd.DataFrame, anomaly_scores: np.ndarray) -> pd.DataFrame:
        """
        Detect fraud patterns in claims data.
        
        Returns:
            DataFrame with fraud_type, confidence, and explanation columns
        """
        results = pd.DataFrame(index=df.index)
        results['fraud_type'] = None
        results['fraud_confidence'] = 0.0
        results['fraud_explanation'] = ""
        
        # Run all detection rules
        upcoding = self._detect_upcoding(df)
        ghost_billing = self._detect_ghost_billing(df)
        behavioral = self._detect_behavioral_anomalies(df)
        
        # Combine results
        for idx in df.index:
            fraud_types = []
            confidences = []
            explanations = []
            
            # Check up-coding
            if upcoding['is_fraud'].get(idx, False):
                fraud_types.append("Up-coding")
                confidences.append(upcoding['confidence'].get(idx, 0))
                explanations.append(upcoding['explanation'].get(idx, ""))
            
            # Check ghost billing
            if ghost_billing['is_fraud'].get(idx, False):
                fraud_types.append("Ghost Billing")
                confidences.append(ghost_billing['confidence'].get(idx, 0))
                explanations.append(ghost_billing['explanation'].get(idx, ""))
            
            # Check behavioral anomalies
            if behavioral['is_fraud'].get(idx, False):
                fraud_types.append("Behavioral Anomaly")
                confidences.append(behavioral['confidence'].get(idx, 0))
                explanations.append(behavioral['explanation'].get(idx, ""))
            
            # Boost confidence if ML also flagged it
            if idx < len(anomaly_scores) and anomaly_scores[idx] > 0.7:
                if confidences:
                    confidences = [min(c * 1.2, 1.0) for c in confidences]
                else:
                    fraud_types.append("ML Anomaly")
                    confidences.append(anomaly_scores[idx])
                    explanations.append("Detected by machine learning models")
            
            if fraud_types:
                results.at[idx, 'fraud_type'] = ", ".join(fraud_types)
                results.at[idx, 'fraud_confidence'] = max(confidences)
                results.at[idx, 'fraud_explanation'] = " | ".join(explanations)
        
        logger.info(f"Detected {(results['fraud_confidence'] > 0).sum()} potential fraud cases")
        
        return results
    
    def _detect_upcoding(self, df: pd.DataFrame) -> Dict:
        """Detect up-coding: inflated costs for procedures."""
        results = {'is_fraud': {}, 'confidence': {}, 'explanation': {}}
        
        # Calculate average cost per procedure
        procedure_stats = df.groupby('procedure_code')['claim_amount'].agg(['mean', 'std'])
        
        for idx, row in df.iterrows():
            proc_code = row['procedure_code']
            amount = row['claim_amount']
            
            if proc_code in procedure_stats.index:
                mean_cost = procedure_stats.loc[proc_code, 'mean']
                std_cost = procedure_stats.loc[proc_code, 'std']
                
                if std_cost > 0:
                    z_score = (amount - mean_cost) / std_cost
                    
                    # Flag if cost is significantly higher
                    if z_score > 2.5:
                        results['is_fraud'][idx] = True
                        results['confidence'][idx] = min(0.6 + (z_score - 2.5) * 0.1, 0.95)
                        results['explanation'][idx] = (
                            f"Claim amount ${amount:.2f} is {z_score:.1f}σ above "
                            f"average ${mean_cost:.2f} for procedure {proc_code}"
                        )
        
        return results
    
    def _detect_ghost_billing(self, df: pd.DataFrame) -> Dict:
        """Detect ghost billing: duplicate patients, impossible timelines."""
        results = {'is_fraud': {}, 'confidence': {}, 'explanation': {}}
        
        df['admission_date'] = pd.to_datetime(df['admission_date'])
        df['discharge_date'] = pd.to_datetime(df['discharge_date'])
        
        # Check for duplicate patient IDs with overlapping dates
        for patient_id in df['patient_id'].unique():
            patient_claims = df[df['patient_id'] == patient_id].sort_values('admission_date')
            
            if len(patient_claims) > 1:
                for i in range(len(patient_claims) - 1):
                    current = patient_claims.iloc[i]
                    next_claim = patient_claims.iloc[i + 1]
                    
                    # Check for overlapping admissions
                    if current['discharge_date'] > next_claim['admission_date']:
                        idx = next_claim.name
                        results['is_fraud'][idx] = True
                        results['confidence'][idx] = 0.85
                        results['explanation'][idx] = (
                            f"Patient {patient_id} has overlapping hospital admissions: "
                            f"discharged {current['discharge_date'].date()} but admitted "
                            f"{next_claim['admission_date'].date()}"
                        )
        
        # Check for impossible stay durations
        for idx, row in df.iterrows():
            stay_duration = (row['discharge_date'] - row['admission_date']).days
            
            if stay_duration < 0:
                results['is_fraud'][idx] = True
                results['confidence'][idx] = 0.95
                results['explanation'][idx] = (
                    f"Discharge date {row['discharge_date'].date()} is before "
                    f"admission date {row['admission_date'].date()}"
                )
            elif stay_duration > 365:
                results['is_fraud'][idx] = True
                results['confidence'][idx] = 0.75
                results['explanation'][idx] = (
                    f"Unusually long hospital stay: {stay_duration} days"
                )
        
        return results
    
    def _detect_behavioral_anomalies(self, df: pd.DataFrame) -> Dict:
        """Detect behavioral anomalies: excessive claims, repeated procedures."""
        results = {'is_fraud': {}, 'confidence': {}, 'explanation': {}}
        
        # Excessive claims per hospital per day
        if 'created_at' in df.columns:
            df['created_date'] = pd.to_datetime(df['created_at']).dt.date
            daily_claims = df.groupby(['hospital_id', 'created_date']).size()
            
            for idx, row in df.iterrows():
                hospital_id = row['hospital_id']
                date = pd.to_datetime(row.get('created_at', pd.Timestamp.now())).date()
                claims_count = daily_claims.get((hospital_id, date), 0)
                
                if claims_count > 50:  # Threshold for suspicious volume
                    results['is_fraud'][idx] = True
                    results['confidence'][idx] = min(0.5 + (claims_count - 50) * 0.01, 0.9)
                    results['explanation'][idx] = (
                        f"Hospital {hospital_id} submitted {claims_count} claims on {date}, "
                        "which is unusually high"
                    )
        
        # Repeated procedures for same patient
        procedure_counts = df.groupby(['patient_id', 'procedure_code']).size()
        
        for idx, row in df.iterrows():
            patient_id = row['patient_id']
            proc_code = row['procedure_code']
            count = procedure_counts.get((patient_id, proc_code), 0)
            
            if count > 5:  # Same procedure more than 5 times
                if idx not in results['is_fraud']:
                    results['is_fraud'][idx] = True
                    results['confidence'][idx] = min(0.6 + (count - 5) * 0.05, 0.9)
                    results['explanation'][idx] = (
                        f"Patient {patient_id} has {count} claims for procedure {proc_code}, "
                        "indicating possible billing repetition"
                    )
        
        return results
