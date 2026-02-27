"""Process hospital_claims.csv and generate comprehensive reports."""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))

import pandas as pd
from sqlalchemy.orm import Session
from backend.database.models import SessionLocal, init_db, Claim
from backend.services.data_ingestion import DataIngestionService
from backend.services.fraud_analysis import FraudAnalysisService
from backend.services.llm_service import LLMReportGenerator
from backend.services.blockchain_audit import get_blockchain_stats, verify_audit_integrity
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Process hospital claims and generate reports."""
    
    # Initialize database
    logger.info("Initializing database...")
    init_db()
    
    # Load CSV
    logger.info("Loading hospital_claims.csv...")
    df = pd.read_csv('data/hospital_claims.csv')
    logger.info(f"Loaded {len(df)} claims from hospital_claims.csv")
    
    # Initialize services
    data_service = DataIngestionService()
    fraud_service = FraudAnalysisService()
    llm_service = LLMReportGenerator()
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Validate schema
        logger.info("Validating data schema...")
        is_valid, errors = data_service.validate_schema(df)
        if not is_valid:
            logger.error(f"Schema validation failed: {errors}")
            return
        
        # Clean data
        logger.info("Cleaning data...")
        df = data_service.clean_data(df)
        
        # Ingest to database
        logger.info("Ingesting data to database...")
        stats = data_service.ingest_to_database(df, db)
        logger.info(f"Ingestion complete: {stats}")
        
        # Run fraud analysis
        logger.info("Running fraud analysis (Classical + Quantum + Blockchain)...")
        fraud_service.analyze_claims(db)
        logger.info("Fraud analysis complete!")
        
        # Get blockchain stats
        logger.info("Verifying blockchain integrity...")
        is_valid = verify_audit_integrity()
        blockchain_stats = get_blockchain_stats()
        logger.info(f"Blockchain valid: {is_valid}")
        logger.info(f"Blockchain stats: {blockchain_stats}")
        
        # Generate comprehensive report
        logger.info("Generating fraud risk report...")
        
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
        
        # Save report to file
        logger.info("Saving report to file...")
        with open('FRAUD_ANALYSIS_REPORT.txt', 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("SURAKSHAnet - FRAUD ANALYSIS REPORT\n")
            f.write("Ayushman Bharat PM-JAY | सुरक्षा नेट\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Total Claims Analyzed: {len(df)}\n")
            f.write(f"High-Risk Claims Detected: {len(flagged_claims)}\n")
            f.write(f"Blockchain Blocks: {blockchain_stats.get('total_blocks', 0)}\n")
            f.write(f"Blockchain Valid: {is_valid}\n")
            f.write("\n" + "=" * 80 + "\n")
            f.write("DETAILED FRAUD ANALYSIS\n")
            f.write("=" * 80 + "\n\n")
            f.write(report)
            f.write("\n\n" + "=" * 80 + "\n")
            f.write("HIGH-RISK CLAIMS SUMMARY\n")
            f.write("=" * 80 + "\n\n")
            
            for claim in flagged_claims[:20]:  # Top 20
                f.write(f"Claim ID: {claim.claim_id}\n")
                f.write(f"Hospital: {claim.hospital_id}\n")
                f.write(f"Amount: ₹{claim.claim_amount:,.2f}\n")
                f.write(f"Risk Score: {claim.risk_score:.1f}/100\n")
                f.write(f"Risk Level: {claim.risk_level}\n")
                f.write(f"Fraud Type: {claim.fraud_type or 'N/A'}\n")
                f.write(f"Explanation: {claim.fraud_explanation or 'N/A'}\n")
                f.write("-" * 80 + "\n\n")
        
        logger.info("Report saved to FRAUD_ANALYSIS_REPORT.txt")
        
        # Print summary
        print("\n" + "=" * 80)
        print("PROCESSING COMPLETE!")
        print("=" * 80)
        print(f"Total Claims: {len(df)}")
        print(f"High-Risk Claims: {len(flagged_claims)}")
        print(f"Fraud Rate: {len(flagged_claims)/len(df)*100:.1f}%")
        print(f"Blockchain Blocks: {blockchain_stats.get('total_blocks', 0)}")
        print(f"Blockchain Valid: {is_valid}")
        print(f"\nReport saved to: FRAUD_ANALYSIS_REPORT.txt")
        print("=" * 80 + "\n")
        
    except Exception as e:
        logger.error(f"Error processing claims: {e}", exc_info=True)
    finally:
        db.close()


if __name__ == "__main__":
    main()
