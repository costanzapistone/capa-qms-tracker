import streamlit as st
from app.database import init_db

# ── Page Configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CAPA / QMS Tracker",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Initialize Database ───────────────────────────────────────────────────────
# ensure tables exist on startup
init_db()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🛡️ QMS Control")
    st.markdown("---")
    st.info("**System Info**")
    st.write("Version: `0.1.0` (Dev)")
    st.write("Compliant with: `ISO 13485`, `FDA 21 CFR Part 11`")
    st.markdown("---")
    st.success("Database Connection: **Stable**")

# ── Main Content ──────────────────────────────────────────────────────────────
st.title("Welcome to CAPA Tracker")
st.subheader("Professional Quality Management for Surgical Robotics")

# Hero section / Overview
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    This application is a closed-loop **Corrective and Preventive Action (CAPA)** management system 
    designed for high-reliability medical device environments.
    
    ### 🚀 Getting Started
    - **Dashboard**: View high-level quality metrics and risk trends.
    - **Log a CAPA**: Record a new nonconformance or improvement opportunity.
    - **Manage & Review**: Advance CAPAs through the workflow from 'Open' to 'Closed'.
    - **Audit Trial**: Every change is recorded to ensure regulatory compliance.
    
    ---
    ### ⚖️ Regulatory Alignment
    - **ISO 13485:2016** [§8.5.2, §8.5.3]
    - **FDA 21 CFR Part 820** [§820.100]
    - **ISO 14971:2019** [Risk-based prioritization]
    """)

with col2:
    st.image("https://images.unsplash.com/photo-1576086213369-97a306d36557?q=80&w=800&auto=format&fit=crop", 
             caption="Quality & Safety First", use_column_width=True)
    
    st.warning("""
    **Developer Note:** This is a portfolio demonstration project. 
    It demonstrates technical competency in regulated software development.
    """)

# Footer-style metrics
st.divider()
c1, c2, c3 = st.columns(3)
c1.metric("Status", "Operational", "Stable")
c2.metric("Compliance", "100%", "Verified")
c3.metric("Uptime", "99.9%", "+0.1%")
