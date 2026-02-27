"""Generate realistic demo data with synthetic fraud patterns."""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)


def generate_demo_data(n_records=10000, fraud_rate=0.15):
    """
    Generate realistic healthcare claims data with fraud patterns.
    
    Args:
        n_records: Number of claims to generate
        fraud_rate: Proportion of fraudulent claims
    """
    print(f"Generating {n_records} claims with {fraud_rate*100}% fraud rate...")
    
    # Define realistic values
    hospitals = [f"H{str(i).zfill(4)}" for i in range(1, 51)]
    diagnosis_codes = ["J18.9", "I10", "E11.9", "M54.5", "K21.9", "F41.1", "N39.0", "J44.9", "I25.10", "E78.5"]
    procedure_codes = ["99213", "99214", "99215", "99232", "99233", "99291", "99292", "36415", "80053", "93000"]
    
    # Base costs for procedures (realistic Indian healthcare costs in INR)
    procedure_base_costs = {
        "99213": 1500,
        "99214": 2500,
        "99215": 3500,
        "99232": 4000,
        "99233": 5000,
        "99291": 8000,
        "99292": 10000,
        "36415": 500,
        "80053": 1200,
        "93000": 1800
    }
    
    claims = []
    
    # Generate normal claims
    n_normal = int(n_records * (1 - fraud_rate))
    
    for i in range(n_normal):
        claim_id = f"CLM{str(i+1).zfill(8)}"
        patient_id = f"P{str(random.randint(1, 5000)).zfill(6)}"
        hospital_id = random.choice(hospitals)
        diagnosis_code = random.choice(diagnosis_codes)
        procedure_code = random.choice(procedure_codes)
        
        # Normal cost with small variation
        base_cost = procedure_base_costs[procedure_code]
        claim_amount = base_cost * np.random.uniform(0.8, 1.2)
        
        # Random dates
        admission_date = datetime.now() - timedelta(days=random.randint(1, 365))
        stay_duration = random.randint(1, 7)
        discharge_date = admission_date + timedelta(days=stay_duration)
        
        claims.append({
            'claim_id': claim_id,
            'patient_id': patient_id,
            'hospital_id': hospital_id,
            'diagnosis_code': diagnosis_code,
            'procedure_code': procedure_code,
            'claim_amount': round(claim_amount, 2),
            'admission_date': admission_date.strftime('%Y-%m-%d'),
            'discharge_date': discharge_date.strftime('%Y-%m-%d')
        })
    
    # Generate fraudulent claims with different patterns
    n_fraud = n_records - n_normal
    
    # Pattern 1: Up-coding (inflated costs)
    n_upcoding = int(n_fraud * 0.4)
    for i in range(n_upcoding):
        claim_id = f"CLM{str(n_normal + i + 1).zfill(8)}"
        patient_id = f"P{str(random.randint(1, 5000)).zfill(6)}"
        hospital_id = random.choice(hospitals[:10])  # Concentrate in few hospitals
        diagnosis_code = random.choice(diagnosis_codes)
        procedure_code = random.choice(procedure_codes)
        
        # Inflated cost (2-5x normal)
        base_cost = procedure_base_costs[procedure_code]
        claim_amount = base_cost * np.random.uniform(2.0, 5.0)
        
        admission_date = datetime.now() - timedelta(days=random.randint(1, 365))
        stay_duration = random.randint(1, 7)
        discharge_date = admission_date + timedelta(days=stay_duration)
        
        claims.append({
            'claim_id': claim_id,
            'patient_id': patient_id,
            'hospital_id': hospital_id,
            'diagnosis_code': diagnosis_code,
            'procedure_code': procedure_code,
            'claim_amount': round(claim_amount, 2),
            'admission_date': admission_date.strftime('%Y-%m-%d'),
            'discharge_date': discharge_date.strftime('%Y-%m-%d')
        })
    
    # Pattern 2: Ghost billing (duplicate patients, impossible timelines)
    n_ghost = int(n_fraud * 0.3)
    for i in range(n_ghost):
        claim_id = f"CLM{str(n_normal + n_upcoding + i + 1).zfill(8)}"
        patient_id = f"P{str(random.randint(1, 100)).zfill(6)}"  # Reuse patient IDs
        hospital_id = random.choice(hospitals[:15])
        diagnosis_code = random.choice(diagnosis_codes)
        procedure_code = random.choice(procedure_codes)
        
        base_cost = procedure_base_costs[procedure_code]
        claim_amount = base_cost * np.random.uniform(0.9, 1.5)
        
        # Overlapping dates or impossible timelines
        admission_date = datetime.now() - timedelta(days=random.randint(1, 180))
        
        if random.random() < 0.3:
            # Discharge before admission
            discharge_date = admission_date - timedelta(days=random.randint(1, 3))
        else:
            # Very short or overlapping stays
            discharge_date = admission_date + timedelta(hours=random.randint(1, 12))
        
        claims.append({
            'claim_id': claim_id,
            'patient_id': patient_id,
            'hospital_id': hospital_id,
            'diagnosis_code': diagnosis_code,
            'procedure_code': procedure_code,
            'claim_amount': round(claim_amount, 2),
            'admission_date': admission_date.strftime('%Y-%m-%d'),
            'discharge_date': discharge_date.strftime('%Y-%m-%d')
        })
    
    # Pattern 3: Behavioral anomalies (excessive claims)
    n_behavioral = n_fraud - n_upcoding - n_ghost
    
    # Create spike in claims for specific hospitals
    fraud_hospitals = random.sample(hospitals[:20], 5)
    spike_date = datetime.now() - timedelta(days=random.randint(30, 90))
    
    for i in range(n_behavioral):
        claim_id = f"CLM{str(n_normal + n_upcoding + n_ghost + i + 1).zfill(8)}"
        patient_id = f"P{str(random.randint(1, 5000)).zfill(6)}"
        hospital_id = random.choice(fraud_hospitals)
        diagnosis_code = random.choice(diagnosis_codes)
        procedure_code = random.choice(procedure_codes)
        
        base_cost = procedure_base_costs[procedure_code]
        claim_amount = base_cost * np.random.uniform(1.0, 2.0)
        
        # Cluster claims around spike date
        admission_date = spike_date + timedelta(days=random.randint(-3, 3))
        stay_duration = random.randint(1, 5)
        discharge_date = admission_date + timedelta(days=stay_duration)
        
        claims.append({
            'claim_id': claim_id,
            'patient_id': patient_id,
            'hospital_id': hospital_id,
            'diagnosis_code': diagnosis_code,
            'procedure_code': procedure_code,
            'claim_amount': round(claim_amount, 2),
            'admission_date': admission_date.strftime('%Y-%m-%d'),
            'discharge_date': discharge_date.strftime('%Y-%m-%d')
        })
    
    # Create DataFrame
    df = pd.DataFrame(claims)
    
    # Shuffle
    df = df.sample(frac=1).reset_index(drop=True)
    
    # Save to CSV
    output_path = 'data/mock_claims.csv'
    df.to_csv(output_path, index=False)
    
    print(f"✓ Generated {len(df)} claims")
    print(f"✓ Saved to {output_path}")
    print(f"\nData Summary:")
    print(f"  Total Claims: {len(df)}")
    print(f"  Unique Patients: {df['patient_id'].nunique()}")
    print(f"  Unique Hospitals: {df['hospital_id'].nunique()}")
    print(f"  Date Range: {df['admission_date'].min()} to {df['admission_date'].max()}")
    print(f"  Total Amount: ₹{df['claim_amount'].sum():,.2f}")
    print(f"  Average Claim: ₹{df['claim_amount'].mean():,.2f}")
    
    return df


if __name__ == "__main__":
    import os
    
    # Create data directory
    os.makedirs('data', exist_ok=True)
    
    # Generate data
    df = generate_demo_data(n_records=10000, fraud_rate=0.15)
    
    print("\n✓ Demo data generation complete!")
