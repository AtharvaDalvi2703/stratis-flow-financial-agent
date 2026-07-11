import streamlit as st
import tempfile
import os
from graph import app_graph, parse_pdf

# 1. Page Configuration
st.set_page_config(page_title="Stratis-Flow", page_icon="⚡", layout="wide")

# 2. Advanced CSS Injection (The FinTech Glow-Up)
st.markdown("""
    <style>
    /* Global background and font adjustments */
    .stApp {
        background: radial-gradient(circle at top left, #1e293b, #0f172a);
        color: #f8fafc;
    }
    
    /* Premium Gradient Header */
    .main-header { 
        font-size: 3.5rem; 
        font-weight: 800; 
        background: -webkit-linear-gradient(45deg, #3b82f6, #10b981);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
        padding-bottom: 0px;
        line-height: 1.2;
    }
    
    .sub-header { 
        font-size: 1.2rem; 
        color: #94a3b8; 
        font-weight: 400; 
        margin-top: 5px;
        margin-bottom: 2rem;
    }

    /* Style the Drag and Drop Uploader */
    [data-testid="stFileUploadDropzone"] {
        background-color: rgba(30, 41, 59, 0.4) !important;
        border: 2px dashed #475569 !important;
        border-radius: 16px !important;
        padding: 2rem !important;
        transition: all 0.3s ease !important;
    }
    
    [data-testid="stFileUploadDropzone"]:hover {
        background-color: rgba(59, 130, 246, 0.1) !important;
        border-color: #3b82f6 !important;
        box-shadow: 0 0 15px rgba(59, 130, 246, 0.2) !important;
    }

    /* Style the KPI Metrics */
    [data-testid="stMetricValue"] {
        font-size: 2.5rem !important;
        font-weight: 800 !important;
        color: #ffffff !important;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 1.1rem !important;
        color: #94a3b8 !important;
    }

    /* Clean up the expander box */
    .streamlit-expanderHeader {
        background-color: #1e293b !important;
        border-radius: 8px !important;
    }
    </style>
""", unsafe_allow_html=True)

# Main UI Rendering
st.markdown('<div class="main-header">Stratis-Flow</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Autonomous Wealth Onboarding & Risk Profiling Pipeline</div>', unsafe_allow_html=True)

uploaded_file = st.file_uploader("Upload Client Financial Document (.pdf)", type=["pdf"])

if uploaded_file is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_path = tmp_file.name

    with st.spinner("Extracting Document Layers..."):
        raw_text = parse_pdf(tmp_path)
    
    os.remove(tmp_path)

    initial_state = {
        "raw_text": raw_text,
        "extracted_profile": None,
        "validation_error": "",
        "retry_count": 0,
        "human_review_required": False,
        "strategic_brief": ""
    }

    with st.spinner("Executing Multi-Agent Validation Loop..."):
        final_state = app_graph.invoke(initial_state)

    st.markdown("---")

    # The Fail-Safe UI
    if final_state["human_review_required"]:
        st.error("🚨 **PIPELINE HALTED: Fiduciary Discrepancy Detected**")
        st.warning(f"**Audit Log:** {final_state['validation_error']}")
        st.info("The document contains mathematically invalid data. Manual advisor review is required before CRM ingestion.")
    
    # The Premium Success Dashboard
    else:
        st.success("✅ **PIPELINE COMPLETE: Data cryptographically validated and ready for CRM.**")
        
        # Calculate real numbers for the dashboard
        profile = final_state["extracted_profile"]
        total_assets = sum(a.value for a in profile.assets)
        total_liabs = sum(l.amount for l in profile.liabilities)
        
        # Financial KPI Row
        st.markdown("### 📊 Client Snapshot")
        m1, m2, m3 = st.columns(3)
        m1.metric(label="Verified Total Assets", value=f"${total_assets:,.2f}")
        m2.metric(label="Verified Total Liabilities", value=f"${total_liabs:,.2f}", delta="-Debt", delta_color="normal")
        m3.metric(label="Audited Net Worth", value=f"${profile.stated_net_worth:,.2f}")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Split layout for Insight vs Data
        col1, col2 = st.columns([1.5, 1])
        
        with col1:
            st.markdown("### 🧠 Strategic Advisory Brief")
            st.info(final_state["strategic_brief"], icon="💡")
            
        with col2:
            st.markdown("### 🗄️ CRM Payload")
            with st.expander("View Raw Extracted JSON", expanded=True):
                st.json(profile.model_dump())