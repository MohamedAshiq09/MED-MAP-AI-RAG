# 🏥 MedMap AI - Intelligent Healthcare Coordination System

## Overview

MedMap AI is an advanced healthcare intelligence platform that uses **Agentic AI** and **Intelligent Document Parsing (IDP)** to coordinate medical resources, detect healthcare gaps, and optimize patient care delivery. Built for the global healthcare coordination challenge, this system aims to reduce patient treatment time by 100× through intelligent automation.

## 🎯 Key Features

### Core Capabilities

1. **Intelligent Document Parsing (IDP)**
   - Extracts medical capabilities from unstructured text
   - Synthesizes structured and unstructured facility data
   - Uses LLM-based entity extraction with Gemini

2. **Multi-Step Agentic System**
   - 5-step reasoning pipeline with LangGraph
   - Autonomous decision-making and analysis
   - Full citation tracking at each step

3. **Medical Desert Detection**
   - Identifies regions with critical healthcare gaps
   - Calculates severity scores for resource allocation
   - Detects suspicious facility claims and anomalies

4. **Geographic Visualization**
   - Interactive maps with Folium
   - Heatmaps showing patient refusal hotspots
   - Color-coded facility markers by capacity

5. **Citation System**
   - Row-level data citations
   - Step-level tracing with MLFlow
   - Full transparency for NGO planners

## 🏗️ Architecture

```
User Query
    ↓
Streamlit UI
    ↓
Healthcare Agent (LangGraph)
    ↓
┌─────────────────────────────────────┐
│ Step 1: Retrieve & Parse (IDP)     │
│ Step 2: Analyze Service Gaps       │
│ Step 3: Detect Anomalies           │
│ Step 4: Generate Recommendations   │
│ Step 5: Synthesize Answer          │
└─────────────────────────────────────┘
    ↓
Results + Citations + Map Visualization
```

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd MedMap-AI

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
echo "GEMINI_API_KEY=your_api_key_here" > .env
```

### Running the Application

```bash
# Load data into database
python load_to_db.py

# Build FAISS index for RAG
python test_rag.py

# Start the Streamlit app
streamlit run app.py
```

The application will open at `http://localhost:8501`

## 📊 Application Pages

### 1. Dashboard
- Real-time metrics and KPIs
- Service capacity analysis
- Infrastructure adequacy scores

### 2. Data Management
- Upload CSV datasets
- Store in SQLite database
- Build FAISS vector indexes

### 3. AI Agent Chat
- Multi-step agentic reasoning
- Natural language queries
- Full citation tracking
- Agent step visualization

### 4. Geographic Analysis
- Interactive facility maps
- Service type filtering
- Capacity heatmaps
- Medical desert visualization

### 5. Gap Detection
- Critical service gaps
- Anomaly detection
- Medical desert identification
- Severity scoring

### 6. Analytics
- Temporal trends
- Service deep dives
- Executive reports
- CSV export

## 🤖 Agentic System

The Healthcare Agent executes 5 reasoning steps:

1. **Retrieve & Parse**: Uses RAG to find relevant documents, extracts capabilities with IDP
2. **Analyze Gaps**: Identifies service shortages and capacity issues
3. **Detect Anomalies**: Flags suspicious claims and data quality issues
4. **Generate Recommendations**: Creates actionable insights for resource allocation
5. **Synthesize Answer**: Combines all findings with full citations

## 📈 Example Queries

- "Which services have critical capacity shortages?"
- "Identify facilities with suspicious claims or anomalies"
- "Where are the medical deserts in our system?"
- "Which service needs urgent intervention?"
- "Show me facilities with high refusal rates but high satisfaction scores"

## 🗺️ Geographic Features

- **Facility Markers**: Color-coded by capacity (green=good, red=critical)
- **Heatmaps**: Show patient refusal concentration
- **Gap Zones**: Highlight medical desert regions
- **Interactive Popups**: Detailed facility information

## 📚 Technology Stack

- **Frontend**: Streamlit
- **AI/ML**: Google Gemini, LangChain, LangGraph
- **Vector Store**: FAISS
- **Embeddings**: HuggingFace (all-MiniLM-L6-v2)
- **Database**: SQLite
- **Visualization**: Folium, Plotly
- **Tracking**: MLFlow
- **NLP**: spaCy (optional)

## 🎯 Hackathon Alignment

### Evaluation Criteria Coverage

- **Technical Accuracy (35%)**: Multi-step agent with anomaly detection
- **IDP Innovation (30%)**: LLM-based capability extraction from unstructured text
- **Social Impact (25%)**: Medical desert detection with severity scoring
- **User Experience (10%)**: Intuitive multi-page interface for NGO planners

### Stretch Goals Implemented

✅ Row-level and step-level citations  
✅ Interactive map visualization  
✅ Anomaly detection system  
✅ Planning system for non-technical users  
✅ MLFlow experiment tracking

## 📁 Project Structure

```
MedMap-AI/
├── app.py                      # Main Streamlit application
├── src/
│   ├── agent_system.py         # LangGraph agentic system
│   ├── idp_agent.py           # Intelligent Document Parsing
│   ├── desert_detector.py     # Medical desert detection
│   ├── map_viz.py             # Geographic visualization
│   ├── analysis.py            # Enhanced Q&A system
│   ├── rag.py                 # RAG with FAISS
│   ├── database.py            # SQLite operations
│   ├── schema.py              # Pydantic models
│   ├── mlflow_tracker.py      # Experiment tracking
│   └── ...
├── data/
│   └── hospitals.csv          # Sample dataset
├── db/
│   └── medmap.db             # SQLite database
├── vector_store/
│   └── faiss_index/          # FAISS vector store
└── requirements.txt          # Python dependencies
```

## 🔧 Configuration

### Environment Variables

```bash
GEMINI_API_KEY=your_gemini_api_key
```

### Database

SQLite database at `db/medmap.db` with schema:
- week, month, service, available_beds
- patients_request, patients_admitted, patients_refused
- patient_satisfaction, staff_morale, event

## 🌟 Key Innovations

1. **Agentic Reasoning**: Not just RAG - true multi-step autonomous reasoning
2. **IDP System**: Extracts structured medical data from free-form text
3. **Medical Desert Detection**: Identifies underserved regions with severity scoring
4. **Full Transparency**: Citations at both row and step levels
5. **Geographic Intelligence**: Visual analysis of healthcare distribution

## 🚀 Future Enhancements

- Real GPS coordinates for actual facility locations
- Integration with Virtue Foundation Ghana dataset
- Real-time data streaming
- Predictive analytics for capacity planning
- Mobile-responsive interface
- Multi-language support

## 📝 License

MIT License

## 👥 Contributors

Built for the Healthcare Coordination Hackathon 2024

## 🙏 Acknowledgments

- Virtue Foundation for the challenge and dataset
- Databricks for platform support
- Google Gemini for AI capabilities

---

**MedMap AI** - Reducing patient treatment time by 100× through intelligent coordination 🚀
