"""
Test Intelligent Document Parsing (IDP)
"""
from src.idp_agent import extract_capabilities_from_text, synthesize_facility_info

print("=" * 60)
print("TESTING INTELLIGENT DOCUMENT PARSING (IDP)")
print("=" * 60)

# Test 1: Extract from unstructured text
test_text = """
Emergency Service at City Hospital
We provide 24/7 emergency care with trauma specialists on duty.
Equipment includes defibrillators, ventilators, and advanced monitoring systems.
Our team consists of emergency physicians, trauma surgeons, and critical care nurses.
We perform emergency surgeries, trauma stabilization, and acute care procedures.
"""

print("\n📄 Test Text:")
print(test_text)

print("\n🔍 Extracting capabilities...")
capabilities = extract_capabilities_from_text(test_text, "emergency")

print("\n✅ Extracted Capabilities:")
print(f"  Procedures: {capabilities.procedures}")
print(f"  Equipment: {capabilities.equipment}")
print(f"  Specialties: {capabilities.specialties}")
print(f"  Staff Types: {capabilities.staff_types}")

# Test 2: Synthesize facility info
print("\n" + "=" * 60)
print("TEST 2: Synthesize Facility Information")
print("=" * 60)

structured_data = {
    'available_beds': 50,
    'patients_request': 200,
    'patients_admitted': 45,
    'patients_refused': 155,
    'patient_satisfaction': 75,
    'staff_morale': 60,
    'event': 'flu outbreak'
}

synthesized = synthesize_facility_info(structured_data, "emergency")
print("\n📊 Synthesized Text:")
print(synthesized)

print("\n" + "=" * 60)
print("TEST RESULT: ✅ PASSED" if len(capabilities.procedures) > 0 else "TEST RESULT: ❌ FAILED")
print("=" * 60)
