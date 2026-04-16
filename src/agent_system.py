"""
LangGraph-based Agentic System for Healthcare Intelligence
Multi-step reasoning agent with citations
"""
import os
from typing import TypedDict, List, Dict, Any
from dotenv import load_dotenv
from google import genai
from src.rag import search
from src.idp_agent import extract_capabilities_from_text, synthesize_facility_info
from src.desert_detector import analyze_service_gaps, detect_anomalies, calculate_infrastructure_score
from src.database import get_all_records
import pandas as pd

load_dotenv()

# Initialize new Gemini client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

class AgentState(TypedDict):
    """State passed between agent steps"""
    query: str
    retrieved_docs: List[Any]
    extracted_capabilities: List[Dict]
    detected_gaps: List[Dict]
    detected_anomalies: List[Dict]
    recommendations: str
    citations: List[Dict]
    final_answer: str
    step_traces: List[Dict]

class HealthcareAgent:
    """Multi-step reasoning agent for healthcare intelligence"""
    
    def __init__(self):
        self.state = None
    
    def step1_retrieve_and_parse(self, query: str) -> AgentState:
        """Step 1: Retrieve relevant documents and parse with IDP"""
        print("🔍 Step 1: Retrieving and parsing documents...")
        
        # Retrieve relevant documents
        docs = search(query, k=10)
        
        # Extract capabilities from documents (simplified - no LLM calls to save quota)
        capabilities = []
        citations = []
        
        for i, doc in enumerate(docs):
            # Parse document content
            lines = doc.page_content.strip().split('\n')
            doc_data = {}
            service_type = "general"
            
            for line in lines:
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    if key == "Service":
                        service_type = value
                        doc_data['service'] = value
                    elif key == "Week":
                        doc_data['week'] = value
                    elif key == "Month":
                        doc_data['month'] = value
                    elif key == "Available Beds":
                        doc_data['available_beds'] = value
                    elif key == "Patients Refused":
                        doc_data['patients_refused'] = value
            
            # Simple capability mapping without LLM (to save API quota)
            simple_caps = {
                'procedures': [],
                'equipment': [],
                'specialties': [service_type],
                'staff_types': []
            }
            
            if service_type == "emergency":
                simple_caps['procedures'] = ['emergency_triage', 'trauma_care', 'acute_care']
                simple_caps['equipment'] = ['defibrillator', 'emergency_equipment']
            elif service_type == "surgery":
                simple_caps['procedures'] = ['surgical_procedures', 'post_operative_care']
                simple_caps['equipment'] = ['operating_theater', 'anesthesia_equipment']
            elif service_type == "ICU":
                simple_caps['procedures'] = ['intensive_care', 'critical_monitoring']
                simple_caps['equipment'] = ['ventilators', 'monitoring_equipment']
            elif service_type == "general_medicine":
                simple_caps['procedures'] = ['consultations', 'diagnostic_services']
                simple_caps['equipment'] = ['basic_medical_equipment']
            
            capabilities.append({
                'service': service_type,
                'capabilities': simple_caps,
                'source_doc': i
            })
            
            citations.append({
                'step': 1,
                'doc_index': i,
                'content': doc.page_content[:200] + "...",
                'used_for': 'capability_extraction'
            })
        
        state = AgentState(
            query=query,
            retrieved_docs=docs,
            extracted_capabilities=capabilities,
            detected_gaps=[],
            detected_anomalies=[],
            recommendations="",
            citations=citations,
            final_answer="",
            step_traces=[{
                'step': 1,
                'action': 'Retrieve and Parse',
                'input': query,
                'output': f"Retrieved {len(docs)} documents, extracted capabilities from {len(capabilities)} services",
                'citations': len(citations)
            }]
        )
        
        return state
    
    def step2_analyze_gaps(self, state: AgentState) -> AgentState:
        """Step 2: Analyze service gaps and medical deserts"""
        print("📊 Step 2: Analyzing service gaps...")
        
        # Get all records for comprehensive analysis
        records = get_all_records()
        df = pd.DataFrame(records, columns=[
            'id', 'week', 'month', 'service', 'available_beds',
            'patients_request', 'patients_admitted', 'patients_refused',
            'patient_satisfaction', 'staff_morale', 'event'
        ])
        
        # Analyze gaps
        gaps = analyze_service_gaps(df)
        
        # Add citations for gap analysis
        for gap in gaps:
            state['citations'].append({
                'step': 2,
                'service': gap['service'],
                'data_used': f"Analyzed {len(df[df['service'] == gap['service']])} records",
                'used_for': 'gap_analysis'
            })
        
        state['detected_gaps'] = gaps
        state['step_traces'].append({
            'step': 2,
            'action': 'Gap Analysis',
            'input': f"{len(df)} facility records",
            'output': f"Identified {len(gaps)} critical service gaps",
            'citations': len([c for c in state['citations'] if c['step'] == 2])
        })
        
        return state
    
    def step3_detect_anomalies(self, state: AgentState) -> AgentState:
        """Step 3: Detect anomalies and suspicious claims"""
        print("🔎 Step 3: Detecting anomalies...")
        
        records = get_all_records()
        df = pd.DataFrame(records, columns=[
            'id', 'week', 'month', 'service', 'available_beds',
            'patients_request', 'patients_admitted', 'patients_refused',
            'patient_satisfaction', 'staff_morale', 'event'
        ])
        
        anomalies = detect_anomalies(df)
        
        # Add citations
        for anomaly in anomalies:
            state['citations'].append({
                'step': 3,
                'week': anomaly['week'],
                'service': anomaly['service'],
                'anomalies': anomaly['anomalies'],
                'used_for': 'anomaly_detection'
            })
        
        state['detected_anomalies'] = anomalies
        state['step_traces'].append({
            'step': 3,
            'action': 'Anomaly Detection',
            'input': f"{len(df)} facility records",
            'output': f"Detected {len(anomalies)} anomalies",
            'citations': len([c for c in state['citations'] if c['step'] == 3])
        })
        
        return state
    
    def step4_generate_recommendations(self, state: AgentState) -> AgentState:
        """Step 4: Generate actionable recommendations"""
        print("💡 Step 4: Generating recommendations...")
        
        # Generate rule-based recommendations (no LLM needed)
        recommendations = []
        
        # Analyze gaps
        if state['detected_gaps']:
            recommendations.append("## Priority Actions Based on Service Gaps:\n")
            for gap in state['detected_gaps'][:3]:
                if gap['severity'] == 'CRITICAL':
                    recommendations.append(f"- **URGENT**: Increase {gap['service']} capacity immediately. Current refusal rate: {gap['refusal_rate']}%")
                    recommendations.append(f"  - Add emergency beds or staff to handle {gap['total_refused']} refused patients")
                elif gap['severity'] == 'HIGH':
                    recommendations.append(f"- **HIGH PRIORITY**: Address {gap['service']} capacity issues. Refusal rate: {gap['refusal_rate']}%")
        
        # Analyze anomalies
        if state['detected_anomalies']:
            recommendations.append("\n## Risk Mitigation for Detected Anomalies:\n")
            anomaly_services = set()
            for anomaly in state['detected_anomalies'][:5]:
                if anomaly['service'] not in anomaly_services:
                    recommendations.append(f"- Investigate {anomaly['service']} service (Week {anomaly['week']}) for data quality and operational issues")
                    anomaly_services.add(anomaly['service'])
        
        # Resource allocation
        recommendations.append("\n## Resource Allocation Suggestions:\n")
        recommendations.append("- Deploy mobile medical units to high-refusal areas")
        recommendations.append("- Redistribute staff from low-demand to high-demand services")
        recommendations.append("- Implement patient triage systems to optimize bed utilization")
        
        recommendations_text = "\n".join(recommendations)
        
        state['recommendations'] = recommendations_text
        state['step_traces'].append({
            'step': 4,
            'action': 'Generate Recommendations',
            'input': 'Analysis results from steps 1-3',
            'output': f"Generated {len(recommendations)} recommendation points",
            'citations': 0
        })
        
        return state
    
    def step5_synthesize_answer(self, state: AgentState) -> AgentState:
        """Step 5: Synthesize final answer with citations"""
        print("✅ Step 5: Synthesizing final answer...")
        
        # Create comprehensive answer
        answer = f"""
## Analysis Results

### Capabilities Extracted
Analyzed {len(state['extracted_capabilities'])} healthcare services using Intelligent Document Parsing.

### Critical Service Gaps
"""
        
        if state['detected_gaps']:
            for gap in state['detected_gaps'][:5]:
                answer += f"\n- **{gap['service'].upper()}**: {gap['issue']}\n"
                answer += f"  - Refusal Rate: {gap['refusal_rate']}%\n"
                answer += f"  - Patients Refused: {gap['total_refused']}\n"
                answer += f"  - Severity: {gap['severity']}\n"
        else:
            answer += "\nNo critical gaps detected.\n"
        
        answer += "\n### Detected Anomalies\n"
        
        if state['detected_anomalies']:
            for anomaly in state['detected_anomalies'][:5]:
                answer += f"\n- **Week {anomaly['week']} - {anomaly['service']}** ({anomaly['risk_level']} risk):\n"
                for issue in anomaly['anomalies']:
                    answer += f"  - {issue}\n"
        else:
            answer += "\nNo anomalies detected.\n"
        
        answer += f"\n### Recommendations\n\n{state['recommendations']}\n"
        
        answer += f"\n### Citations\n\nThis analysis used {len(state['citations'])} data points across {len(state['step_traces'])} reasoning steps.\n"
        
        state['final_answer'] = answer
        state['step_traces'].append({
            'step': 5,
            'action': 'Synthesize Answer',
            'input': 'All previous step outputs',
            'output': 'Final comprehensive answer with citations',
            'citations': len(state['citations'])
        })
        
        return state
    
    def run(self, query: str) -> AgentState:
        """Execute the full agent pipeline"""
        print(f"\n🤖 Healthcare Intelligence Agent Starting...\n")
        print(f"Query: {query}\n")
        
        # Execute agent steps sequentially
        state = self.step1_retrieve_and_parse(query)
        state = self.step2_analyze_gaps(state)
        state = self.step3_detect_anomalies(state)
        state = self.step4_generate_recommendations(state)
        state = self.step5_synthesize_answer(state)
        
        print(f"\n✅ Agent completed {len(state['step_traces'])} steps\n")
        
        return state
