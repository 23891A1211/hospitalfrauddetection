"""Data ingestion and validation service."""

import pandas as pd
from typing import List, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from backend.database.models import Claim
import logging

logger = logging.getLogger(__name__)


class DataIngestionService:
    """Handle data ingestion, validation, and storage."""
    
    REQUIRED_COLUMNS = [
        'claim_id', 'patient_id', 'hospital_id',
        'diagnosis_code', 'procedure_code', 'claim_amount',
        'admission_date', 'discharge_date'
    ]
    
    # Column name variations for auto-detection
    COLUMN_ALIASES = {
        'claim_id': ['claim_id', 'claimid', 'claim', 'id', 'claim_number'],
        'patient_id': ['patient_id', 'patientid', 'patient', 'patient_number'],
        'hospital_id': ['hospital_id', 'hospitalid', 'hospital', 'provider_id', 'provider'],
        'diagnosis_code': ['diagnosis_code', 'diagnosis', 'icd_code', 'icd10', 'diag_code'],
        'procedure_code': ['procedure_code', 'procedure', 'cpt_code', 'proc_code'],
        'claim_amount': ['claim_amount', 'amount', 'total_amount', 'billed_amount', 'charge'],
        'admission_date': ['admission_date', 'admit_date', 'admission', 'start_date', 'from_date'],
        'discharge_date': ['discharge_date', 'discharge', 'end_date', 'to_date']
    }
    
    def _normalize_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize column names to match expected schema."""
        # Convert all column names to lowercase and remove spaces
        df.columns = df.columns.str.lower().str.strip().str.replace(' ', '_')
        
        # Map variations to standard names
        column_mapping = {}
        for standard_name, aliases in self.COLUMN_ALIASES.items():
            for col in df.columns:
                if col in [a.lower() for a in aliases]:
                    column_mapping[col] = standard_name
                    break
        
        if column_mapping:
            df = df.rename(columns=column_mapping)
            logger.info(f"Normalized columns: {column_mapping}")
        
        return df
    
    def validate_schema(self, df: pd.DataFrame) -> tuple[bool, List[str]]:
        """
        Validate that DataFrame has required columns and types.
        Auto-normalizes column names first.
        
        Returns:
            (is_valid, error_messages)
        """
        errors = []
        
        # Normalize column names
        df = self._normalize_column_names(df)
        
        # Check required columns
        missing_cols = set(self.REQUIRED_COLUMNS) - set(df.columns)
        if missing_cols:
            errors.append(f"Missing required columns: {missing_cols}")
            errors.append(f"Available columns: {list(df.columns)}")
            errors.append(f"Hint: Ensure CSV has columns for claim ID, patient ID, hospital ID, diagnosis, procedure, amount, and dates")
        
        if errors:
            return False, errors
        
        # Check data types (more lenient)
        try:
            pd.to_numeric(df['claim_amount'], errors='coerce')
        except:
            errors.append("claim_amount must be convertible to numeric")
        
        # Check for negative amounts
        numeric_amounts = pd.to_numeric(df['claim_amount'], errors='coerce')
        if (numeric_amounts < 0).any():
            errors.append("claim_amount cannot be negative")
        
        return len(errors) == 0, errors
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and preprocess data."""
        logger.info(f"Cleaning {len(df)} records")
        
        # Normalize column names first
        df = self._normalize_column_names(df)
        
        # Remove duplicates
        initial_count = len(df)
        if 'claim_id' in df.columns:
            df = df.drop_duplicates(subset=['claim_id'], keep='first')
            if len(df) < initial_count:
                logger.warning(f"Removed {initial_count - len(df)} duplicate claim_ids")
        
        # Handle missing values
        available_required = [col for col in self.REQUIRED_COLUMNS if col in df.columns]
        df = df.dropna(subset=available_required)
        
        # Convert dates with multiple format support
        date_columns = ['admission_date', 'discharge_date']
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce', infer_datetime_format=True)
        
        # Remove records with invalid dates
        if 'admission_date' in df.columns and 'discharge_date' in df.columns:
            df = df.dropna(subset=['admission_date', 'discharge_date'])
        
        # Convert and ensure positive amounts
        if 'claim_amount' in df.columns:
            df['claim_amount'] = pd.to_numeric(df['claim_amount'], errors='coerce')
            df = df.dropna(subset=['claim_amount'])
            df = df[df['claim_amount'] > 0]
        
        # Strip whitespace from string columns
        string_cols = ['claim_id', 'patient_id', 'hospital_id', 'diagnosis_code', 'procedure_code']
        for col in string_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
        
        logger.info(f"Cleaned data: {len(df)} records remaining")
        
        return df
    
    def ingest_to_database(self, df: pd.DataFrame, db: Session) -> Dict[str, int]:
        """
        Store cleaned data in database.
        
        Returns:
            Statistics about ingestion
        """
        logger.info(f"Ingesting {len(df)} records to database")
        
        inserted = 0
        updated = 0
        errors = 0
        
        for _, row in df.iterrows():
            try:
                # Check if claim already exists
                existing = db.query(Claim).filter(Claim.claim_id == row['claim_id']).first()
                
                if existing:
                    # Update existing record
                    for col in self.REQUIRED_COLUMNS:
                        setattr(existing, col, row[col])
                    updated += 1
                else:
                    # Insert new record
                    claim = Claim(
                        claim_id=row['claim_id'],
                        patient_id=row['patient_id'],
                        hospital_id=row['hospital_id'],
                        diagnosis_code=row['diagnosis_code'],
                        procedure_code=row['procedure_code'],
                        claim_amount=float(row['claim_amount']),
                        admission_date=row['admission_date'],
                        discharge_date=row['discharge_date'],
                        created_at=datetime.utcnow()
                    )
                    db.add(claim)
                    inserted += 1
                
                # Commit in batches
                if (inserted + updated) % 100 == 0:
                    db.commit()
                    
            except Exception as e:
                logger.error(f"Error ingesting claim {row['claim_id']}: {e}")
                errors += 1
                db.rollback()
        
        # Final commit
        db.commit()
        
        stats = {
            'inserted': inserted,
            'updated': updated,
            'errors': errors,
            'total': len(df)
        }
        
        logger.info(f"Ingestion complete: {stats}")
        
        return stats
