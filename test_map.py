"""
Test Map Visualization
"""
from src.database import get_all_records
from src.desert_detector import analyze_service_gaps, detect_anomalies
from src.map_viz import create_facility_map, create_gap_analysis_map
import pandas as pd

print("=" * 60)
print("TESTING MAP VISUALIZATION")
print("=" * 60)

# Load data
records = get_all_records()
df = pd.DataFrame(records, columns=[
    'id', 'week', 'month', 'service', 'available_beds',
    'patients_request', 'patients_admitted', 'patients_refused',
    'patient_satisfaction', 'staff_morale', 'event'
])

gaps = analyze_service_gaps(df)
anomalies = detect_anomalies(df)

print(f"\n📊 Data loaded: {len(df)} records")
print(f"📊 Gaps: {len(gaps)}, Anomalies: {len(anomalies)}")

# Test 1: Create facility map
print("\n" + "=" * 60)
print("TEST 1: Facility Map Creation")
print("=" * 60)

try:
    facility_map = create_facility_map(df, gaps, anomalies)
    print("✅ Facility map created successfully")
    print(f"   Map center: [5.6037, -0.1870] (Accra, Ghana)")
    print(f"   Layers: {len(df['service'].unique())} service types")
    
    # Save map
    facility_map.save('outputs/facility_map.html')
    print("   Saved to: outputs/facility_map.html")
    test1_passed = True
except Exception as e:
    print(f"❌ Failed: {e}")
    test1_passed = False

# Test 2: Create gap analysis map
print("\n" + "=" * 60)
print("TEST 2: Gap Analysis Map Creation")
print("=" * 60)

try:
    gap_map = create_gap_analysis_map(gaps)
    print("✅ Gap analysis map created successfully")
    print(f"   Medical deserts marked: {len(gaps)}")
    
    # Save map
    gap_map.save('outputs/gap_map.html')
    print("   Saved to: outputs/gap_map.html")
    test2_passed = True
except Exception as e:
    print(f"❌ Failed: {e}")
    test2_passed = False

print("\n" + "=" * 60)
print("TEST RESULT: ✅ PASSED" if (test1_passed and test2_passed) else "TEST RESULT: ❌ FAILED")
print("=" * 60)
print("\n💡 Open the HTML files in your browser to view the maps!")
