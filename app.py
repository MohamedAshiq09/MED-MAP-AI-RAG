import streamlit as st
import pandas as pd
from streamlit_folium import st_folium

from src.database import create_table, insert_record, get_all_records
from src.extractor import row_to_record
from src.analysis import ask_question
from src.rag import build_faiss_index
from src.desert_detector import analyze_service_gaps, detect_anomalies, identify_medical_deserts, calculate_infrastructure_score
from src.map_viz import create_facility_map, create_gap_analysis_map

st.set_page_config(page_title="MedMap AI", layout="wide", page_icon="🏥")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🏥 MedMap AI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Intelligent Healthcare Coordination System with Agentic AI</div>', unsafe_allow_html=True)

# Initialize database
create_table()

# Sidebar navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", [
    "📊 Dashboard",
    "📥 Data Management", 
    "🤖 AI Agent Chat",
    "🗺️ Geographic Analysis",
    "🔍 Gap Detection",
    "📈 Analytics"
])

# Load data if exists
try:
    records = get_all_records()
    if records:
        df = pd.DataFrame(records, columns=[
            'id', 'week', 'month', 'service', 'available_beds',
            'patients_request', 'patients_admitted', 'patients_refused',
            'patient_satisfaction', 'staff_morale', 'event'
        ])
    else:
        df = None
except:
    df = None

# ==================== DASHBOARD PAGE ====================
if page == "📊 Dashboard":
    st.header("Healthcare Intelligence Dashboard")
    
    if df is not None and len(df) > 0:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Facilities", len(df))
        with col2:
            st.metric("Total Patients Served", f"{df['patients_admitted'].sum():,}")
        with col3:
            st.metric("Patients Refused", f"{df['patients_refused'].sum():,}", 
                     delta=f"-{(df['patients_refused'].sum()/df['patients_request'].sum()*100):.1f}%")
        with col4:
            st.metric("Avg Satisfaction", f"{df['patient_satisfaction'].mean():.1f}%")
        
        st.markdown("---")
        
        # Quick insights
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📉 Service Capacity Analysis")
            service_summary = df.groupby('service').agg({
                'patients_refused': 'sum',
                'patients_request': 'sum'
            })
            service_summary['refusal_rate'] = (service_summary['patients_refused'] / 
                                               service_summary['patients_request'] * 100)
            st.bar_chart(service_summary['refusal_rate'])
        
        with col2:
            st.subheader("😊 Patient Satisfaction by Service")
            satisfaction = df.groupby('service')['patient_satisfaction'].mean()
            st.bar_chart(satisfaction)
        
        # Infrastructure scores
        st.subheader("🏗️ Infrastructure Adequacy Scores")
        df['infrastructure_score'] = df.apply(calculate_infrastructure_score, axis=1)
        infra_by_service = df.groupby('service')['infrastructure_score'].mean().sort_values()
        st.bar_chart(infra_by_service)
        
    else:
        st.info("📁 No data loaded. Please upload data in the Data Management section.")

# ==================== DATA MANAGEMENT PAGE ====================
elif page == "📥 Data Management":
    st.header("Data Management")
    
    uploaded_file = st.file_uploader("Upload Weekly Service Dataset (CSV)", type=["csv"])
    
    if uploaded_file:
        df_upload = pd.read_csv(uploaded_file)
        st.success("✅ Dataset uploaded successfully!")
        st.dataframe(df_upload.head(10))
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📥 Store into Database", use_container_width=True):
                with st.spinner("Storing data..."):
                    for _, row in df_upload.iterrows():
                        record = row_to_record(row)
                        insert_record(record)
                st.success("✅ Stored into database successfully!")
                st.rerun()
        
        with col2:
            if st.button("🧠 Build FAISS Index", use_container_width=True):
                with st.spinner("Building FAISS index for AI search..."):
                    build_faiss_index()
                st.success("✅ FAISS index built successfully!")
    
    # Show current data
    if df is not None and len(df) > 0:
        st.markdown("---")
        st.subheader("Current Database")
        st.dataframe(df, use_container_width=True)
        st.info(f"Total records: {len(df)}")

# ==================== AI AGENT CHAT PAGE ====================
elif page == "🤖 AI Agent Chat":
    st.header("Agentic AI Healthcare Assistant")
    st.markdown("Ask complex questions and get multi-step reasoning with citations")
    
    # Example queries
    with st.expander("💡 Example Queries"):
        st.markdown("""
        - Which services have critical capacity shortages?
        - Identify facilities with suspicious claims or anomalies
        - Where are the medical deserts in our system?
        - Which service needs urgent intervention?
        - Show me facilities with high refusal rates but high satisfaction scores
        - Analyze emergency service capacity across all weeks
        """)
    
    question = st.text_input("Ask your question:", placeholder="Which service has the highest patient refusal rate?")
    
    use_agent = st.checkbox("Use Advanced Agentic System (Multi-step reasoning)", value=True)
    
    if st.button("🚀 Ask", use_container_width=True):
        if question.strip() != "":
            with st.spinner("🤖 Agent is thinking through multiple reasoning steps..."):
                answer, docs, state = ask_question(question)
            
            # Display answer
            st.markdown("### 📝 Answer")
            st.markdown(answer)
            
            # Show agent traces
            if use_agent and 'step_traces' in state:
                st.markdown("---")
                st.markdown("### 🔍 Agent Reasoning Steps")
                
                for trace in state['step_traces']:
                    with st.expander(f"Step {trace['step']}: {trace['action']}"):
                        st.write(f"**Input:** {trace['input']}")
                        st.write(f"**Output:** {trace['output']}")
                        st.write(f"**Citations Used:** {trace['citations']}")
            
            # Show citations
            if 'citations' in state and state['citations']:
                st.markdown("---")
                st.markdown("### 📚 Citations & Data Sources")
                
                citation_df = pd.DataFrame(state['citations'])
                st.dataframe(citation_df, use_container_width=True)
                st.info(f"Total data points used: {len(state['citations'])}")
            
            # Show retrieved documents
            st.markdown("---")
            st.markdown("### 📄 Retrieved Documents")
            for i, doc in enumerate(docs[:5]):
                with st.expander(f"Document {i+1}"):
                    st.code(doc.page_content)
        else:
            st.warning("Please enter a question")

# ==================== GEOGRAPHIC ANALYSIS PAGE ====================
elif page == "🗺️ Geographic Analysis":
    st.header("Geographic Facility Analysis")
    
    if df is not None and len(df) > 0:
        # Analyze gaps and anomalies
        gaps = analyze_service_gaps(df)
        anomalies = detect_anomalies(df)
        
        tab1, tab2 = st.tabs(["🗺️ Facility Map", "⚠️ Gap Analysis Map"])
        
        with tab1:
            st.subheader("Interactive Facility Map")
            st.markdown("Explore facilities by service type and capacity")
            
            facility_map = create_facility_map(df, gaps, anomalies)
            st_folium(facility_map, width=1200, height=600)
            
            st.info("💡 Click on markers to see facility details. Use layer control to filter by service type.")
        
        with tab2:
            st.subheader("Medical Desert Analysis")
            st.markdown("Red zones indicate critical service gaps")
            
            if gaps:
                gap_map = create_gap_analysis_map(gaps)
                st_folium(gap_map, width=1200, height=600)
            else:
                st.success("✅ No critical gaps detected!")
    else:
        st.info("📁 No data available. Please upload data first.")

# ==================== GAP DETECTION PAGE ====================
elif page == "🔍 Gap Detection":
    st.header("Medical Desert & Gap Detection")
    
    if df is not None and len(df) > 0:
        # Analyze gaps
        gaps = analyze_service_gaps(df)
        anomalies = detect_anomalies(df)
        deserts = identify_medical_deserts(df)
        
        # Display gaps
        st.subheader("🚨 Critical Service Gaps")
        if gaps:
            for gap in gaps:
                severity_color = "🔴" if gap['severity'] == 'CRITICAL' else "🟠"
                st.markdown(f"{severity_color} **{gap['service'].upper()}**")
                st.markdown(f"- {gap['issue']}")
                st.markdown(f"- Refusal Rate: **{gap['refusal_rate']}%**")
                st.markdown(f"- Total Refused: **{gap['total_refused']}** patients")
                st.markdown(f"- Severity Score: **{gap['severity_score']:.1f}/100**")
                st.markdown("---")
        else:
            st.success("✅ No critical gaps detected!")
        
        # Display anomalies
        st.subheader("⚠️ Detected Anomalies")
        if anomalies:
            for anomaly in anomalies[:10]:
                risk_icon = "🔴" if anomaly['risk_level'] == 'HIGH' else "🟡"
                with st.expander(f"{risk_icon} Week {anomaly['week']} - {anomaly['service']} ({anomaly['risk_level']} Risk)"):
                    for issue in anomaly['anomalies']:
                        st.markdown(f"- {issue}")
        else:
            st.success("✅ No anomalies detected!")
        
        # Display medical deserts
        st.subheader("🏜️ Medical Deserts Identified")
        if deserts:
            for desert in deserts[:10]:
                st.markdown(f"### {desert.region}")
                st.markdown(f"**Severity Score:** {desert.severity_score}/100")
                st.markdown(f"**Missing Capabilities:**")
                for cap in desert.missing_capabilities:
                    st.markdown(f"- {cap}")
                st.markdown(f"**Estimated Affected Population:** {desert.affected_population_estimate:,} patients refused")
                st.markdown("---")
        else:
            st.success("✅ No medical deserts identified!")
    else:
        st.info("📁 No data available. Please upload data first.")

# ==================== ANALYTICS PAGE ====================
elif page == "📈 Analytics":
    st.header("Advanced Analytics")
    
    if df is not None and len(df) > 0:
        tab1, tab2, tab3 = st.tabs(["📊 Trends", "🔬 Deep Dive", "📋 Reports"])
        
        with tab1:
            st.subheader("Temporal Trends")
            
            # Refusal trends over time
            st.markdown("#### Patient Refusal Trends by Week")
            weekly_refusals = df.groupby('week')['patients_refused'].sum()
            st.line_chart(weekly_refusals)
            
            # Satisfaction trends
            st.markdown("#### Patient Satisfaction Trends")
            weekly_satisfaction = df.groupby('week')['patient_satisfaction'].mean()
            st.line_chart(weekly_satisfaction)
        
        with tab2:
            st.subheader("Service Deep Dive")
            
            selected_service = st.selectbox("Select Service", df['service'].unique())
            service_df = df[df['service'] == selected_service]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Beds", service_df['available_beds'].sum())
                st.metric("Total Requests", service_df['patients_request'].sum())
                st.metric("Total Admitted", service_df['patients_admitted'].sum())
            
            with col2:
                st.metric("Total Refused", service_df['patients_refused'].sum())
                refusal_rate = (service_df['patients_refused'].sum() / 
                               service_df['patients_request'].sum() * 100)
                st.metric("Refusal Rate", f"{refusal_rate:.1f}%")
                st.metric("Avg Satisfaction", f"{service_df['patient_satisfaction'].mean():.1f}%")
            
            st.dataframe(service_df, use_container_width=True)
        
        with tab3:
            st.subheader("Executive Summary Report")
            
            total_requests = df['patients_request'].sum()
            total_admitted = df['patients_admitted'].sum()
            total_refused = df['patients_refused'].sum()
            
            st.markdown(f"""
            ### Healthcare System Performance Report
            
            **Overall Metrics:**
            - Total Patient Requests: {total_requests:,}
            - Total Patients Admitted: {total_admitted:,}
            - Total Patients Refused: {total_refused:,}
            - System Refusal Rate: {(total_refused/total_requests*100):.2f}%
            - Average Patient Satisfaction: {df['patient_satisfaction'].mean():.1f}%
            - Average Staff Morale: {df['staff_morale'].mean():.1f}%
            
            **Service Breakdown:**
            """)
            
            service_report = df.groupby('service').agg({
                'available_beds': 'sum',
                'patients_request': 'sum',
                'patients_admitted': 'sum',
                'patients_refused': 'sum',
                'patient_satisfaction': 'mean',
                'staff_morale': 'mean'
            }).round(2)
            
            st.dataframe(service_report, use_container_width=True)
            
            if st.button("📥 Download Report as CSV"):
                csv = service_report.to_csv()
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name="medmap_report.csv",
                    mime="text/csv"
                )
    else:
        st.info("📁 No data available. Please upload data first.")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    MedMap AI - Intelligent Healthcare Coordination System | Powered by Agentic AI & RAG
</div>
""", unsafe_allow_html=True)
    