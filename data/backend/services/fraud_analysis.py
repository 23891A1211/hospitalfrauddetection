"""Fraud analysis service orchestrating ML pipeline."""

import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from backend.database.models import Claim, Hospital, FraudAlert
from ml import FeatureEngineer, AnomalyDetector, FraudDetector, RiskScorer
from ml.quantum_anomaly import QuantumInspiredAnomalyDetector, HybridQuantumClassicalDetector
from backend.services.blockchain_audit import log_claim_ingestion, log_fraud_detection, log_analysis_run
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class FraudAnalysisService:
    """Orchestrate fraud detection pipeline with blockchain audit and quantum detection."""
    
    def __init__(self):
        self.feature_engineer = FeatureEngineer()
        self.anomaly_detector = AnomalyDetector(contamination=0.1)
        self.quantum_detector = QuantumInspiredAnomalyDetector()
        self.hybrid_detector = HybridQuantumClassicalDetector()
        self.fraud_detector = FraudDetector()
        self.risk_scorer = RiskScorer()
        self.is_trained = False
        self.use_quantum = True  # Enable quantum-inspired detection
        self.use_blockchain = True  # Enable blockchain audit trail
    
    def train_models(self, db: Session):
        """Train ML models on existing data."""
        logger.info("Training fraud detection models (Classical + Quantum)")
        
        # Load training data
        claims = db.query(Claim).all()
        if len(claims) < 100:
            logger.warning("Insufficient data for training. Need at least 100 claims.")
            return False
        
        df = pd.DataFrame([{
            'claim_id': c.claim_id,
            'patient_id': c.patient_id,
            'hospital_id': c.hospital_id,
            'diagnosis_code': c.diagnosis_code,
            'procedure_code': c.procedure_code,
            'claim_amount': c.claim_amount,
            'admission_date': c.admission_date,
            'discharge_date': c.discharge_date,
            'created_at': c.created_at
        } for c in claims])
        
        # Engineer features
        features = self.feature_engineer.fit_transform(df)
        
        # Train classical anomaly detector
        self.anomaly_detector.fit(features)
        
        # Get classical scores for hybrid training
        classical_scores, _ = self.anomaly_detector.predict(features)
        
        # Train quantum-inspired detector
        if self.use_quantum:
            logger.info("Training quantum-inspired anomaly detector...")
            self.quantum_detector.fit(features.values)
            
            # Train hybrid detector
            logger.info("Training hybrid quantum-classical detector...")
            self.hybrid_detector.fit(features.values, classical_scores)
        
        self.is_trained = True
        logger.info("Models trained successfully (Classical + Quantum + Hybrid)")
        
        return True
    
    def analyze_claims(self, db: Session, claim_ids: list = None):
        """
        Run fraud analysis on claims with blockchain audit and quantum detection.
        
        Args:
            db: Database session
            claim_ids: Optional list of specific claim IDs to analyze
        """
        logger.info("Starting fraud analysis (Blockchain + Quantum + Classical)")
        
        # Load claims
        query = db.query(Claim)
        if claim_ids:
            query = query.filter(Claim.claim_id.in_(claim_ids))
        
        claims = query.all()
        if not claims:
            logger.warning("No claims to analyze")
            return
        
        df = pd.DataFrame([{
            'claim_id': c.claim_id,
            'patient_id': c.patient_id,
            'hospital_id': c.hospital_id,
            'diagnosis_code': c.diagnosis_code,
            'procedure_code': c.procedure_code,
            'claim_amount': c.claim_amount,
            'admission_date': c.admission_date,
            'discharge_date': c.discharge_date,
            'created_at': c.created_at
        } for c in claims])
        
        # Train models if not already trained
        if not self.is_trained:
            self.train_models(db)
        
        # Engineer features
        features = self.feature_engineer.transform(df)
        
        # Classical anomaly detection
        classical_scores, anomaly_flags = self.anomaly_detector.predict(features)
        
        # Quantum-inspired detection
        if self.use_quantum:
            logger.info("Running quantum-inspired anomaly detection...")
            quantum_scores, quantum_metrics = self.quantum_detector.predict(features.values)
            
            # Hybrid quantum-classical detection
            hybrid_scores, hybrid_metrics = self.hybrid_detector.predict(
                features.values, classical_scores
            )
            
            # Use hybrid scores as final anomaly scores
            anomaly_scores = hybrid_scores
            logger.info(f"Quantum coherence: {quantum_metrics.get('quantum_coherence', 0):.3f}")
        else:
            anomaly_scores = classical_scores
        
        # Detect fraud patterns
        fraud_results = self.fraud_detector.detect_fraud(df, anomaly_scores)
        
        # Calculate risk scores
        risk_scores, risk_levels = self.risk_scorer.calculate_risk_scores(
            anomaly_scores,
            fraud_results['fraud_confidence'].values,
            df
        )
        
        # Update database and log to blockchain
        for idx, claim in enumerate(claims):
            claim.anomaly_score = float(anomaly_scores[idx])
            claim.anomaly_flag = bool(anomaly_flags[idx])
            claim.risk_score = float(risk_scores[idx])
            claim.risk_level = str(risk_levels[idx])
            claim.fraud_type = fraud_results.loc[idx, 'fraud_type']
            claim.fraud_confidence = float(fraud_results.loc[idx, 'fraud_confidence'])
            claim.fraud_explanation = fraud_results.loc[idx, 'fraud_explanation']
            
            # Blockchain audit trail
            if self.use_blockchain and claim.fraud_confidence > 0.5:
                try:
                    log_fraud_detection(claim.claim_id, {
                        'fraud_type': claim.fraud_type,
                        'confidence': claim.fraud_confidence,
                        'risk_score': claim.risk_score
                    })
                except Exception as e:
                    logger.warning(f"Blockchain logging failed: {e}")
            
            # Create alert for medium and high-risk cases
            if risk_scores[idx] >= 60:  # Lowered from 75 to show more alerts
                self._create_alert(db, claim)
        
        db.commit()
        
        # Update hospital profiles
        self._update_hospital_profiles(db)
        
        # Log analysis run to blockchain
        if self.use_blockchain:
            try:
                log_analysis_run({
                    'total_claims': len(claims),
                    'fraud_detected': int((fraud_results['fraud_confidence'] > 0.5).sum())
                })
            except Exception as e:
                logger.warning(f"Blockchain logging failed: {e}")
        
        logger.info(f"Analysis complete. Processed {len(claims)} claims")
        logger.info(f"Quantum detection: {'Enabled' if self.use_quantum else 'Disabled'}")
        logger.info(f"Blockchain audit: {'Enabled' if self.use_blockchain else 'Disabled'}")
    
    def _create_alert(self, db: Session, claim: Claim):
        """Create fraud alert for high-risk claim."""
        # Check if alert already exists
        existing = db.query(FraudAlert).filter(
            FraudAlert.claim_id == claim.claim_id
        ).first()
        
        if not existing:
            alert = FraudAlert(
                claim_id=claim.claim_id,
                alert_type=claim.fraud_type or "High Risk",
                severity=claim.risk_level,
                message=f"High-risk claim detected: {claim.fraud_explanation or 'Anomalous pattern'}",
                created_at=datetime.utcnow()
            )
            db.add(alert)
    
    def _update_hospital_profiles(self, db: Session):
        """Update hospital risk profiles."""
        claims = db.query(Claim).all()
        df = pd.DataFrame([{
            'hospital_id': c.hospital_id,
            'fraud_confidence': c.fraud_confidence,
            'risk_score': c.risk_score
        } for c in claims])
        
        hospital_profiles = self.risk_scorer.calculate_hospital_risk_profile(df)
        
        for _, row in hospital_profiles.iterrows():
            hospital = db.query(Hospital).filter(
                Hospital.hospital_id == row['hospital_id']
            ).first()
            
            if hospital:
                hospital.total_claims = int(row['total_claims'])
                hospital.fraud_count = int(row['fraud_count'])
                hospital.fraud_rate = float(row['fraud_rate'])
                hospital.risk_score = float(row['avg_risk_score'])
                hospital.risk_level = str(row['risk_level'])
                hospital.last_updated = datetime.utcnow()
            else:
                hospital = Hospital(
                    hospital_id=row['hospital_id'],
                    hospital_name=f"Hospital {row['hospital_id']}",
                    total_claims=int(row['total_claims']),
                    fraud_count=int(row['fraud_count']),
                    fraud_rate=float(row['fraud_rate']),
                    risk_score=float(row['avg_risk_score']),
                    risk_level=str(row['risk_level']),
                    last_updated=datetime.utcnow()
                )
                db.add(hospital)
        
        db.commit()
