from pydantic import BaseModel, Field
from typing import List, Optional

class WeeklyServiceRecord(BaseModel):
    week: int
    month: str
    service: str
    available_beds: int
    patients_request: int
    patients_admitted: int
    patients_refused: int
    patient_satisfaction: float
    staff_morale: float
    event: str

class MedicalCapability(BaseModel):
    """Extracted medical capabilities from unstructured text"""
    procedures: List[str] = Field(default_factory=list, description="Medical procedures offered")
    equipment: List[str] = Field(default_factory=list, description="Medical equipment available")
    specialties: List[str] = Field(default_factory=list, description="Medical specialties")
    staff_types: List[str] = Field(default_factory=list, description="Types of medical staff")
    
class FacilityAnalysis(BaseModel):
    """Analysis result for a medical facility"""
    facility_name: str
    service_type: str
    capabilities: MedicalCapability
    infrastructure_score: float = Field(ge=0, le=100, description="Infrastructure adequacy score")
    anomalies: List[str] = Field(default_factory=list, description="Detected anomalies or suspicious claims")
    risk_level: str = Field(description="low, medium, high, critical")
    
class MedicalDesert(BaseModel):
    """Identified medical desert region"""
    region: str
    missing_capabilities: List[str]
    severity_score: float = Field(ge=0, le=100)
    affected_population_estimate: Optional[int] = None
    nearest_facility_distance: Optional[float] = None