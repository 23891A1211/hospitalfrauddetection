"""Fraud detection API routes."""

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.database import get_db, Claim, Hospital, FraudAlert
from backend.services import DataIngestionService, FraudAnalysisService, LLMReportGenerator
from backend.services.blockchain_audit import (
    get_audit_trail, verify_audit_integrity, get_blockchain_stats,
    audit_blockchain
)
from typing import List
from pydantic import BaseModel
import pandas as pd
import io
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["fraud"])

data_service = DataIngestionService()
fraud_service = FraudAnalysisService()
llm_service = LLMReportGenerator()


class IngestionResponse(BaseModel):
    success: bool
    message: str
    stats: dict


class AnomalyResponse(BaseModel):
    claim_id: str
    anomaly_score: float
    risk_score: float
    risk_level: str
    fraud_type: str
    explanation: str


class DashboardMetrics(BaseModel):
    total_claims: int
    fraud_count: int
    fraud_rate: float
    total_amount: float
    suspicious_amount: float
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int


class HospitalProfile(BaseModel):
    hospital_id: str
    hospital_name: str
    total_claims: int
    fraud_count: int
    fraud_rate: float
    risk_score: float
    risk_level: str
    
    class Config:
        from_attributes = True


@router.post("/ingest-data", response_model=IngestionResponse)
async def ingest_data(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Upload and ingest claims data from CSV file.
    
    Automatically detects column names and runs fraud analysis.
    
    Expected columns (flexible naming):
    - claim_id / claimid / claim / id
    - patient_id / patientid / patient
    - hospital_id / hospitalid / hospital / provider_id
    - diagnosis_code / diagnosis / icd_code
    - procedure_code / procedure / cpt_code
    - claim_amount / amount / total_amount
    - admission_date / admit_date / start_date
    - discharge_date / discharge / end_date
    """
    try:
        # Read CSV
        contents = await file.read()
        df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
        
        logger.info(f"Received CSV with {len(df)} rows and columns: {list(df.columns)}")
        
        # Validate schema (with auto-normalization)
        is_valid, errors = data_service.validate_schema(df)
        if not is_valid:
            raise HTTPException(status_code=400, detail=f"Invalid schema: {errors}")
        
        # Clean data (includes normalization)
        df = data_service.clean_data(df)
        
        # Ingest to database
        stats = data_service.ingest_to_database(df, db)
        
        # Automatically run fraud analysis on new data
        try:
            logger.info("Running automatic fraud analysis on ingested data...")
            fraud_service.analyze_claims(db)
            logger.info("Automatic fraud analysis completed")
        except Exception as e:
            logger.warning(f"Fraud analysis failed but data was ingested: {e}")
        
        return IngestionResponse(
            success=True,
            message=f"Successfully ingested {stats['inserted']} new claims and analyzed for fraud",
            stats=stats
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error ingesting data: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.get("/anomalies", response_model=List[AnomalyResponse])
def get_anomalies(
    min_score: float = 0.7,
    db: Session = Depends(get_db)
):
    """
    Get detected anomalies above threshold.
    
    - **min_score**: Minimum anomaly score (0-1)
    """
    claims = db.query(Claim).filter(
        Claim.anomaly_score >= min_score
    ).order_by(Claim.anomaly_score.desc()).all()
    
    return [
        AnomalyResponse(
            claim_id=c.claim_id,
            anomaly_score=c.anomaly_score,
            risk_score=c.risk_score,
            risk_level=c.risk_level,
            fraud_type=c.fraud_type or "Unknown",
            explanation=c.fraud_explanation or "No explanation available"
        )
        for c in claims
    ]


@router.post("/fraud-detection")
def run_fraud_detection(db: Session = Depends(get_db)):
    """
    Run fraud detection analysis on all claims.
    
    This will:
    1. Train/update ML models
    2. Detect anomalies
    3. Identify fraud patterns
    4. Calculate risk scores
    5. Generate alerts
    """
    try:
        fraud_service.analyze_claims(db)
        
        # Get statistics
        total_claims = db.query(Claim).count()
        fraud_count = db.query(Claim).filter(Claim.fraud_confidence > 0.5).count()
        
        return {
            "success": True,
            "message": "Fraud detection completed",
            "total_claims": total_claims,
            "fraud_detected": fraud_count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/risk-report")
def get_risk_report(db: Session = Depends(get_db)):
    """
    Generate comprehensive fraud risk report using LLM.
    """
    # Get high-risk claims
    flagged_claims = db.query(Claim).filter(
        Claim.risk_score >= 50
    ).order_by(Claim.risk_score.desc()).all()
    
    claims_data = [
        {
            'claim_id': c.claim_id,
            'hospital_id': c.hospital_id,
            'claim_amount': c.claim_amount,
            'risk_score': c.risk_score,
            'risk_level': c.risk_level,
            'fraud_type': c.fraud_type,
            'fraud_explanation': c.fraud_explanation
        }
        for c in flagged_claims
    ]
    
    report = llm_service.generate_fraud_report(claims_data)
    
    return {
        "report": report,
        "flagged_count": len(flagged_claims)
    }


@router.get("/dashboard-metrics", response_model=DashboardMetrics)
def get_dashboard_metrics(db: Session = Depends(get_db)):
    """Get key metrics for dashboard."""
    total_claims = db.query(Claim).count()
    fraud_count = db.query(Claim).filter(Claim.fraud_confidence > 0.5).count()
    
    total_amount = db.query(func.sum(Claim.claim_amount)).scalar() or 0
    
    suspicious_amount = db.query(func.sum(Claim.claim_amount)).filter(
        Claim.fraud_confidence > 0.5
    ).scalar() or 0
    
    high_risk = db.query(Claim).filter(Claim.risk_level == "High").count()
    medium_risk = db.query(Claim).filter(Claim.risk_level == "Medium").count()
    low_risk = db.query(Claim).filter(Claim.risk_level == "Low").count()
    
    return DashboardMetrics(
        total_claims=total_claims,
        fraud_count=fraud_count,
        fraud_rate=fraud_count / total_claims if total_claims > 0 else 0,
        total_amount=float(total_amount),
        suspicious_amount=float(suspicious_amount),
        high_risk_count=high_risk,
        medium_risk_count=medium_risk,
        low_risk_count=low_risk
    )


@router.get("/hospital-risk-profile", response_model=List[HospitalProfile])
def get_hospital_profiles(db: Session = Depends(get_db)):
    """Get risk profiles for all hospitals."""
    hospitals = db.query(Hospital).order_by(Hospital.fraud_rate.desc()).all()
    return hospitals


@router.get("/fraud-alerts")
def get_fraud_alerts(
    unacknowledged_only: bool = True,
    db: Session = Depends(get_db)
):
    """Get fraud alerts."""
    query = db.query(FraudAlert)
    
    if unacknowledged_only:
        query = query.filter(FraudAlert.acknowledged == False)
    
    alerts = query.order_by(FraudAlert.created_at.desc()).limit(50).all()
    
    return [
        {
            "id": a.id,
            "claim_id": a.claim_id,
            "alert_type": a.alert_type,
            "severity": a.severity,
            "message": a.message,
            "created_at": a.created_at,
            "acknowledged": a.acknowledged
        }
        for a in alerts
    ]



@router.get("/blockchain-audit")
def get_blockchain_audit(
    entry_type: str = None,
    db: Session = Depends(get_db)
):
    """
    Get blockchain audit trail entries.
    
    - **entry_type**: Filter by type (claim_ingested, fraud_detected, analysis_run)
    """
    try:
        audit_entries = get_audit_trail(entry_type)
        return {
            "success": True,
            "total_entries": len(audit_entries),
            "entries": audit_entries[-50:]  # Last 50 entries
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/blockchain-verify")
def verify_blockchain(db: Session = Depends(get_db)):
    """
    Verify blockchain integrity.
    
    Returns verification status and chain statistics.
    """
    try:
        is_valid = verify_audit_integrity()
        stats = get_blockchain_stats()
        
        return {
            "success": True,
            "chain_valid": is_valid,
            "blockchain_stats": stats,
            "message": "Blockchain integrity verified" if is_valid else "Blockchain has been tampered with!"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/blockchain-stats")
def get_blockchain_statistics(db: Session = Depends(get_db)):
    """Get blockchain statistics and health metrics."""
    try:
        stats = get_blockchain_stats()
        audit_entries = get_audit_trail()
        
        # Count by type
        entry_types = {}
        for entry in audit_entries:
            entry_type = entry.get('data', {}).get('type', 'unknown')
            entry_types[entry_type] = entry_types.get(entry_type, 0) + 1
        
        return {
            "success": True,
            "blockchain_stats": stats,
            "entry_distribution": entry_types,
            "total_audit_entries": len(audit_entries)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/claim-audit-history/{claim_id}")
def get_claim_audit_history(claim_id: str, db: Session = Depends(get_db)):
    """
    Get complete blockchain audit history for a specific claim.
    
    - **claim_id**: Claim ID to retrieve history for
    """
    try:
        history = audit_blockchain.get_claim_history(claim_id)
        
        return {
            "success": True,
            "claim_id": claim_id,
            "audit_entries": len(history),
            "history": history
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
