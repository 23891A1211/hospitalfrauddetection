"""Claims API routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from backend.database import get_db, Claim
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/api/claims", tags=["claims"])


class ClaimResponse(BaseModel):
    claim_id: str
    patient_id: str
    hospital_id: str
    diagnosis_code: str
    procedure_code: str
    claim_amount: float
    admission_date: datetime
    discharge_date: datetime
    anomaly_score: float
    anomaly_flag: bool
    risk_score: float
    risk_level: str
    fraud_type: Optional[str]
    fraud_confidence: float
    fraud_explanation: Optional[str]
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[ClaimResponse])
def get_claims(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    hospital_id: Optional[str] = None,
    risk_level: Optional[str] = None,
    anomaly_only: bool = False,
    db: Session = Depends(get_db)
):
    """
    Retrieve claims with optional filters.
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    - **hospital_id**: Filter by hospital
    - **risk_level**: Filter by risk level (Low/Medium/High)
    - **anomaly_only**: Only return flagged anomalies
    """
    query = db.query(Claim)
    
    if hospital_id:
        query = query.filter(Claim.hospital_id == hospital_id)
    
    if risk_level:
        query = query.filter(Claim.risk_level == risk_level)
    
    if anomaly_only:
        query = query.filter(Claim.anomaly_flag == True)
    
    claims = query.offset(skip).limit(limit).all()
    
    return claims


@router.get("/{claim_id}", response_model=ClaimResponse)
def get_claim(claim_id: str, db: Session = Depends(get_db)):
    """Get specific claim by ID."""
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    
    return claim
