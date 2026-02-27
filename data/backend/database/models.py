"""Database models for fraud detection system."""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()


class Claim(Base):
    """Healthcare claim record."""
    
    __tablename__ = "claims"
    
    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, unique=True, index=True, nullable=False)
    patient_id = Column(String, index=True, nullable=False)
    hospital_id = Column(String, index=True, nullable=False)
    diagnosis_code = Column(String, nullable=False)
    procedure_code = Column(String, nullable=False)
    claim_amount = Column(Float, nullable=False)
    admission_date = Column(DateTime, nullable=False)
    discharge_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # ML outputs
    anomaly_score = Column(Float, default=0.0)
    anomaly_flag = Column(Boolean, default=False)
    risk_score = Column(Float, default=0.0)
    risk_level = Column(String, default="Low")
    
    # Fraud detection
    fraud_type = Column(String, nullable=True)
    fraud_confidence = Column(Float, default=0.0)
    fraud_explanation = Column(Text, nullable=True)


class Hospital(Base):
    """Hospital risk profile."""
    
    __tablename__ = "hospitals"
    
    id = Column(Integer, primary_key=True, index=True)
    hospital_id = Column(String, unique=True, index=True, nullable=False)
    hospital_name = Column(String, nullable=False)
    total_claims = Column(Integer, default=0)
    fraud_count = Column(Integer, default=0)
    fraud_rate = Column(Float, default=0.0)
    risk_score = Column(Float, default=0.0)
    risk_level = Column(String, default="Low")
    last_updated = Column(DateTime, default=datetime.utcnow)


class FraudAlert(Base):
    """Real-time fraud alerts."""
    
    __tablename__ = "fraud_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    claim_id = Column(String, index=True, nullable=False)
    alert_type = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    acknowledged = Column(Boolean, default=False)


# Database connection
DATABASE_URL = "sqlite:///./fraud_detection.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
