"""
Medical Desert Detection Module
Identifies regions with critical healthcare gaps
"""
import pandas as pd
from typing import List, Dict, Tuple
from src.schema import MedicalDesert

def analyze_service_gaps(df: pd.DataFrame) -> List[Dict]:
    """
    Identify service gaps and medical deserts from facility data
    """
    gaps = []
    
    # Analyze by service type
    service_summary = df.groupby('service').agg({
        'available_beds': 'sum',
        'patients_request': 'sum',
        'patients_admitted': 'sum',
        'patients_refused': 'sum',
        'patient_satisfaction': 'mean'
    }).reset_index()
    
    for _, row in service_summary.iterrows():
        service = row['service']
        total_refused = row['patients_refused']
        total_requests = row['patients_request']
        refusal_rate = (total_refused / total_requests * 100) if total_requests > 0 else 0
        
        # Identify critical gaps
        if refusal_rate > 50:
            gaps.append({
                'service': service,
                'severity': 'CRITICAL',
                'refusal_rate': round(refusal_rate, 2),
                'total_refused': int(total_refused),
                'issue': f'Over 50% of patients refused - severe capacity shortage',
                'severity_score': min(refusal_rate, 100)
            })
        elif refusal_rate > 30:
            gaps.append({
                'service': service,
                'severity': 'HIGH',
                'refusal_rate': round(refusal_rate, 2),
                'total_refused': int(total_refused),
                'issue': f'High patient refusal rate indicates capacity issues',
                'severity_score': refusal_rate
            })
    
    return gaps

def detect_anomalies(df: pd.DataFrame) -> List[Dict]:
    """
    Detect suspicious or anomalous facility claims
    """
    anomalies = []
    
    for _, row in df.iterrows():
        issues = []
        
        # Check for impossible scenarios
        if row['patients_admitted'] > row['available_beds']:
            issues.append(f"Admitted {row['patients_admitted']} patients with only {row['available_beds']} beds - overcrowding")
        
        # Check for suspicious satisfaction scores
        if row['patients_refused'] > 100 and row['patient_satisfaction'] > 90:
            issues.append(f"High satisfaction ({row['patient_satisfaction']}%) despite refusing {row['patients_refused']} patients - suspicious")
        
        # Check for low staff morale with high workload
        if row['patients_request'] > row['available_beds'] * 3 and row['staff_morale'] < 50:
            issues.append(f"Critical staff morale ({row['staff_morale']}%) with extreme workload - burnout risk")
        
        # Check for zero refusals with high demand
        if row['patients_request'] > row['available_beds'] * 2 and row['patients_refused'] == 0:
            issues.append(f"Zero refusals despite {row['patients_request']} requests for {row['available_beds']} beds - data quality issue")
        
        if issues:
            anomalies.append({
                'week': int(row['week']),
                'month': row['month'],
                'service': row['service'],
                'anomalies': issues,
                'risk_level': 'HIGH' if len(issues) > 2 else 'MEDIUM'
            })
    
    return anomalies

def calculate_infrastructure_score(row: pd.Series) -> float:
    """
    Calculate infrastructure adequacy score (0-100)
    """
    # Bed capacity utilization
    capacity_ratio = row['patients_admitted'] / row['available_beds'] if row['available_beds'] > 0 else 0
    capacity_score = 100 if capacity_ratio <= 0.85 else max(0, 100 - (capacity_ratio - 0.85) * 200)
    
    # Refusal rate (lower is better)
    refusal_rate = row['patients_refused'] / row['patients_request'] if row['patients_request'] > 0 else 0
    refusal_score = max(0, 100 - refusal_rate * 100)
    
    # Staff morale
    morale_score = row['staff_morale']
    
    # Patient satisfaction
    satisfaction_score = row['patient_satisfaction']
    
    # Weighted average
    total_score = (
        capacity_score * 0.3 +
        refusal_score * 0.3 +
        morale_score * 0.2 +
        satisfaction_score * 0.2
    )
    
    return round(total_score, 2)

def identify_medical_deserts(df: pd.DataFrame, threshold: float = 40.0) -> List[MedicalDesert]:
    """
    Identify medical desert regions based on infrastructure scores
    """
    deserts = []
    
    # Group by month and service
    for (month, service), group in df.groupby(['month', 'service']):
        avg_score = group.apply(calculate_infrastructure_score, axis=1).mean()
        total_refused = group['patients_refused'].sum()
        
        if avg_score < threshold:
            missing_caps = []
            
            # Determine what's missing based on service type
            if service == 'emergency' and total_refused > 500:
                missing_caps.append('Emergency capacity')
            if service == 'surgery' and total_refused > 200:
                missing_caps.append('Surgical capacity')
            if service == 'ICU' and total_refused > 50:
                missing_caps.append('Critical care beds')
            if service == 'general_medicine' and total_refused > 1000:
                missing_caps.append('General medical capacity')
            
            if missing_caps:
                deserts.append(MedicalDesert(
                    region=f"Month {month} - {service.replace('_', ' ').title()}",
                    missing_capabilities=missing_caps,
                    severity_score=round(100 - avg_score, 2),
                    affected_population_estimate=int(total_refused),
                    nearest_facility_distance=None
                ))
    
    # Sort by severity
    deserts.sort(key=lambda x: x.severity_score, reverse=True)
    
    return deserts
