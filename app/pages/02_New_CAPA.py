import streamlit as st
from datetime import date

from app.capa_manager import (
    create_capa, 
    VALID_SOURCES, 
    VALID_PRODUCT_AREAS
)
from app.risk_calculator import (
    assess_risk, 
    SEVERITY_GUIDE, 
    OCCURRENCE_GUIDE, 
    DETECTION_GUIDE
)

# ── Page Configuration ────────────────────────────────────────────────────────
st.set_page_config(page_title="Log New CAPA", layout="wide")

st.title("📝 Log New CAPA Record")
st.markdown("---")

# ── Session State for Success Handling ────────────────────────────────────────
if "last_capa_id" not in st.session_state:
    st.session_state.last_capa_id = None

# Show success message if a CAPA was just created
if st.session_state.last_capa_id:
    st.success(f"✅ Successfully created **{st.session_state.last_capa_id}**")
    if st.button("Log Another CAPA"):
        st.session_state.last_capa_id = None
        st.rerun()
    st.stop()

# ── Data Entry Implementation ─────────────────────────────────────────────────
# Note: st.form is removed to allow live reactivity for Risk Assessment preview.

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. General Information")
    title = st.text_input("CAPA Title*", placeholder="e.g. Robotic Arm J3 Axis Friction")
    source = st.selectbox("Source*", options=[""] + VALID_SOURCES, index=0)
    product_area = st.selectbox("Product/Process Area*", options=[""] + VALID_PRODUCT_AREAS, index=0)
    
with col2:
    st.subheader("2. Assignment & Timeline")
    assigned_to = st.text_input("Assigned To*", placeholder="Name of responsible engineer")
    due_date = st.date_input("Target Due Date*", min_value=date.today())

st.markdown("---")
st.subheader("3. Problem Description")
description = st.text_area("Detailed Description*", height=150, 
                          placeholder="Describe the nonconformance, the immediate impact, and any initial findings...")

st.markdown("---")
st.subheader("4. Initial Risk Assessment (FMEA)")
st.info("Assign scores from 1 (Low Risk) to 10 (High Risk). Descriptions update automatically.")

risk_col1, risk_col2, risk_col3 = st.columns(3)

with risk_col1:
    severity = st.select_slider("Severity (S)*", options=range(1, 11), value=5, help="Impact on safety/product function")
    st.caption(f"**Guide:** {SEVERITY_GUIDE[severity]}")
    
with risk_col2:
    occurrence = st.select_slider("Occurrence (O)*", options=range(1, 11), value=3, help="Probability of failure happening")
    st.caption(f"**Guide:** {OCCURRENCE_GUIDE[occurrence]}")
    
with risk_col3:
    detection = st.select_slider("Detection (D)*", options=range(1, 11), value=4, help="Likelihood of failing to catch the issue")
    st.caption(f"**Guide:** {DETECTION_GUIDE[detection]}")

# Live RPN Preview - This now updates instantly on every slider move
assessment = assess_risk(severity, occurrence, detection)

st.markdown(f"""
<div style="background-color: {assessment.colour}22; padding: 20px; border-radius: 10px; border: 2px solid {assessment.colour};">
    <h3 style="margin: 0; color: {assessment.colour};">{assessment.icon} Live Risk Preview: {assessment.risk_level}</h3>
    <p style="margin: 5px 0 0 0; font-size: 1.2rem;"><b>Calculated RPN: {assessment.rpn}</b> (S:{severity} × O:{occurrence} × D:{detection})</p>
    <p style="margin: 5px 0 0 0; opacity: 0.8;">{assessment.description}</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Submission using a standard button instead of form_submit_button
if st.button("✅ Create CAPA Record", use_container_width=True, type="primary"):
    # Basic validation
    errors = []
    if not title: errors.append("Title is required.")
    if not source: errors.append("Source is required.")
    if not product_area: errors.append("Product Area is required.")
    if not assigned_to: errors.append("Assigned To is required.")
    if not description: errors.append("Description is required.")
    
    if errors:
        for err in errors:
            st.error(err)
    else:
        try:
            new_capa = create_capa(
                title=title,
                description=description,
                source=source,
                product_area=product_area,
                severity=severity,
                occurrence=occurrence,
                detection=detection,
                assigned_to=assigned_to,
                due_date=due_date.isoformat(),
                created_by="admin_user" 
            )
            st.session_state.last_capa_id = new_capa.capa_number
            st.rerun()
        except Exception as e:
            st.error(f"Failed to create CAPA: {str(e)}")

with st.sidebar:
    st.markdown("### 📋 Pro-Tip")
    st.write("""
    Every CAPA submitted here is automatically assigned a unique ID and initialized in 'Open' status. 
    An audit log entry is generated instantly to record this creation.
    """)
