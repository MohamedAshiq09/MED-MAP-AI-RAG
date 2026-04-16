"""
Intelligent Document Parsing Agent
Extracts medical capabilities from unstructured text
"""
import os
import json
from dotenv import load_dotenv
from google import genai
from src.schema import MedicalCapability

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def extract_capabilities_from_text(text: str, service_type: str) -> MedicalCapability:
    """
    Extract structured medical capabilities from unstructured text
    Uses LLM when available, falls back to rule-based extraction
    """
    
    # Try LLM-based extraction first
    prompt = f"""
You are a medical information extraction expert. Analyze the following text about a {service_type} service and extract:
1. Medical procedures offered (e.g., surgery, cesarean section, dialysis)
2. Medical equipment available (e.g., ultrasound, X-ray, ventilators)
3. Medical specialties (e.g., cardiology, pediatrics, emergency medicine)
4. Types of medical staff (e.g., surgeons, nurses, specialists)

Text to analyze: {text}

Return ONLY a valid JSON object with this exact structure:
{{
    "procedures": ["list of procedures"],
    "equipment": ["list of equipment"],
    "specialties": ["list of specialties"],
    "staff_types": ["list of staff types"]
}}

If a category has no information, return an empty list. Be specific and use medical terminology.
"""
    
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        result_text = response.text.strip()
        
        # Clean up markdown code blocks if present
        if result_text.startswith("```json"):
            result_text = result_text[7:]
        if result_text.startswith("```"):
            result_text = result_text[3:]
        if result_text.endswith("```"):
            result_text = result_text[:-3]
        result_text = result_text.strip()
        
        # Parse JSON
        data = json.loads(result_text)
        return MedicalCapability(**data)
    except Exception as e:
        print(f"LLM extraction failed, using rule-based fallback: {e}")
        # Fallback to rule-based extraction
        return extract_capabilities_rule_based(text, service_type)

def extract_capabilities_rule_based(text: str, service_type: str) -> MedicalCapability:
    """
    Rule-based capability extraction (fallback when LLM unavailable)
    """
    text_lower = text.lower()
    
    # Extract procedures
    procedures = []
    procedure_keywords = {
        'surgery': ['surgery', 'surgical', 'operation', 'cesarean', 'c-section'],
        'emergency': ['emergency', 'trauma', 'acute care', 'stabilization', 'triage'],
        'icu': ['intensive care', 'critical care', 'ventilation', 'life support'],
        'diagnostic': ['diagnosis', 'screening', 'testing', 'examination'],
        'consultation': ['consultation', 'checkup', 'assessment']
    }
    
    for proc_type, keywords in procedure_keywords.items():
        if any(kw in text_lower for kw in keywords):
            procedures.append(proc_type)
    
    # Extract equipment
    equipment = []
    equipment_keywords = [
        'defibrillator', 'ventilator', 'ultrasound', 'x-ray', 'mri', 'ct scan',
        'ecg', 'ekg', 'monitor', 'dialysis', 'anesthesia', 'oxygen', 'iv'
    ]
    
    for equip in equipment_keywords:
        if equip in text_lower:
            equipment.append(equip)
    
    # Extract specialties
    specialties = [service_type]
    specialty_keywords = [
        'cardiology', 'pediatrics', 'obstetrics', 'gynecology', 'neurology',
        'orthopedics', 'oncology', 'radiology', 'anesthesiology', 'psychiatry'
    ]
    
    for spec in specialty_keywords:
        if spec in text_lower:
            specialties.append(spec)
    
    # Extract staff types
    staff_types = []
    staff_keywords = [
        'doctor', 'physician', 'surgeon', 'nurse', 'specialist', 'anesthesiologist',
        'radiologist', 'technician', 'paramedic', 'therapist'
    ]
    
    for staff in staff_keywords:
        if staff in text_lower:
            staff_types.append(staff)
    
    # Add default capabilities based on service type
    if service_type == "emergency" and not procedures:
        procedures = ['emergency_triage', 'trauma_care', 'acute_care']
    elif service_type == "surgery" and not procedures:
        procedures = ['surgical_procedures', 'post_operative_care']
    elif service_type == "ICU" and not procedures:
        procedures = ['intensive_care', 'critical_monitoring']
    elif service_type == "general_medicine" and not procedures:
        procedures = ['consultations', 'diagnostic_services']
    
    return MedicalCapability(
        procedures=procedures,
        equipment=equipment,
        specialties=list(set(specialties)),
        staff_types=list(set(staff_types))
    )

def synthesize_facility_info(structured_data: dict, service_type: str) -> str:
    """
    Create a comprehensive text description from structured facility data
    for IDP processing
    """
    text = f"""
Service Type: {service_type}
Available Beds: {structured_data.get('available_beds', 0)}
Weekly Patient Requests: {structured_data.get('patients_request', 0)}
Patients Admitted: {structured_data.get('patients_admitted', 0)}
Patients Refused: {structured_data.get('patients_refused', 0)}
Patient Satisfaction: {structured_data.get('patient_satisfaction', 0)}%
Staff Morale: {structured_data.get('staff_morale', 0)}%
Special Events: {structured_data.get('event', 'none')}
"""
    
    # Add service-specific capabilities based on service type
    if service_type == "emergency":
        text += "\nCapabilities: Emergency triage, trauma care, acute care, emergency stabilization"
    elif service_type == "surgery":
        text += "\nCapabilities: Surgical procedures, operating theaters, post-operative care, anesthesia"
    elif service_type == "ICU":
        text += "\nCapabilities: Intensive care, critical care monitoring, ventilator support, advanced life support"
    elif service_type == "general_medicine":
        text += "\nCapabilities: General consultations, diagnostic services, inpatient care, chronic disease management"
    
    return text
