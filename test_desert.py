"""
Test Medical Desert Detection
"""
from src.database import get_all_records
from src.desert_detector import analyze_service_gaps, detect_anomalies, identify_medical_deserts
import pandas as pd

print("=" * 60)
print("TESTING MEDICAL DESERT DETECTION")
print("=" * 60)

# Load data
records = get_all_records()
df = pd.DataFrame(records, columns=[
    'id', 'week', 'month', 'service', 'available_beds',
    'patients_request', 'patients_admitted', 'patients_refused',
    'patient_satisfaction', 'staff_morale', 'event'
])

print(f"\n📊 Loaded {len(df)} facility records")

# Test 1: Analyze service gaps
print("\n" + "=" * 60)
print("TEST 1: Service Gap Analysis")
print("=" * 60)

gaps = analyze_service_gaps(df)
print(f"\n✅ Detected {len(gaps)} service gaps")

for gap in gaps[:5]:
    print(f"\n🚨 {gap['severity']} - {gap['service']}")
    print(f"   Issue: {gap['issue']}")
    print(f"   Refusal Rate: {gap['refusal_rate']}%")
    print(f"   Total Refused: {gap['total_refused']}")

# Test 2: Detect anomalies
print("\n" + "=" * 60)
print("TEST 2: Anomaly Detection")
print("=" * 60)

anomalies = detect_anomalies(df)
print(f"\n✅ Detected {len(anomalies)} anomalies")

for anomaly in anomalies[:5]:
    print(f"\n⚠️  Week {anomaly['week']} - {anomaly['service']} ({anomaly['risk_level']} risk)")
    for issue in anomaly['anomalies']:
        print(f"   - {issue}")

# Test 3: Identify medical deserts
print("\n" + "=" * 60)
print("TEST 3: Medical Desert Identification")
print("=" * 60)

deserts = identify_medical_deserts(df)
print(f"\n✅ Identified {len(deserts)} medical deserts")

for desert in deserts[:5]:
    print(f"\n🏜️  {desert.region}")
    print(f"   Severity Score: {desert.severity_score}/100")
    print(f"   Missing: {', '.join(desert.missing_capabilities)}")
    print(f"   Affected: {desert.affected_population_estimate} patients")

print("\n" + "=" * 60)
test_passed = len(gaps) > 0 and len(anomalies) > 0 and len(deserts) > 0
print("TEST RESULT: ✅ PASSED" if test_passed else "TEST RESULT: ❌ FAILED")
print("=" * 60)
