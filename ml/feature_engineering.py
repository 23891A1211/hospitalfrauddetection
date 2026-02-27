"""Feature engineering for fraud detection."""

import pandas as pd
import numpy as np
from datetime import datetime


class FeatureEngineer:
    """Extract and engineer features for ML models."""
    
    def __init__(self):
        self.procedure_avg_costs = {}
        self.hospital_stats = {}
    
    def fit(self, df: pd.DataFrame):
        """Learn statistics from training data."""
        # Calculate average costs per procedure
        self.procedure_avg_costs = df.groupby('procedure_code')['claim_amount'].mean().to_dict()
        
        # Calculate hospital statistics
        self.hospital_stats = df.groupby('hospital_id').agg({
            'claim_amount': ['mean', 'std'],
            'claim_id': 'count'
        }).to_dict()
        
        return self
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform claims data into ML features."""
        features = pd.DataFrame()
        
        # Amount-based features
        features['claim_amount'] = df['claim_amount']
        features['amount_log'] = np.log1p(df['claim_amount'])
        
        # Procedure cost deviation
        features['procedure_avg_cost'] = df['procedure_code'].map(
            self.procedure_avg_costs
        ).fillna(df['claim_amount'].median())
        features['cost_deviation'] = (
            df['claim_amount'] - features['procedure_avg_cost']
        ) / (features['procedure_avg_cost'] + 1)
        
        # Time-based features
        df['admission_date'] = pd.to_datetime(df['admission_date'])
        df['discharge_date'] = pd.to_datetime(df['discharge_date'])
        features['stay_duration'] = (
            df['discharge_date'] - df['admission_date']
        ).dt.total_seconds() / 86400  # days
        features['stay_duration'] = features['stay_duration'].clip(lower=0)
        
        # Patient frequency features
        patient_counts = df.groupby('patient_id').size()
        features['patient_claim_count'] = df['patient_id'].map(patient_counts)
        
        # Hospital volume features
        hospital_counts = df.groupby('hospital_id').size()
        features['hospital_claim_volume'] = df['hospital_id'].map(hospital_counts)
        
        # Procedure frequency per patient
        procedure_patient_counts = df.groupby(['patient_id', 'procedure_code']).size()
        features['procedure_repetition'] = df.apply(
            lambda row: procedure_patient_counts.get((row['patient_id'], row['procedure_code']), 1),
            axis=1
        )
        
        # Time-based anomalies (claims per day)
        if 'created_at' in df.columns:
            df['created_date'] = pd.to_datetime(df['created_at']).dt.date
            daily_claims = df.groupby(['hospital_id', 'created_date']).size()
            features['daily_claim_rate'] = df.apply(
                lambda row: daily_claims.get(
                    (row['hospital_id'], pd.to_datetime(row.get('created_at', datetime.now())).date()), 
                    1
                ),
                axis=1
            )
        else:
            features['daily_claim_rate'] = 1
        
        # Diagnosis-procedure mismatch indicator (simplified)
        features['diag_proc_match'] = (
            df['diagnosis_code'].str[:3] == df['procedure_code'].str[:3]
        ).astype(int)
        
        # Fill any remaining NaN values
        features = features.fillna(0)
        
        return features
    
    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fit and transform in one step."""
        self.fit(df)
        return self.transform(df)
