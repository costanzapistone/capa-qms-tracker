import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date

from app.capa_manager import get_all_capas, get_overdue_capas
from app.risk_calculator import RISK_COLOURS

# ── Page Configuration ────────────────────────────────────────────────────────
st.set_page_config(page_title="Quality Dashboard", layout="wide")

st.title("📊 Quality Management Dashboard")
st.markdown("---")

# ── Fetch Data ────────────────────────────────────────────────────────────────
capas = get_all_capas()
overdue = get_overdue_capas()

if not capas:
    st.info("No CAPA records found. Get started by logging a new nonconformance.")
    st.stop()

# Convert to DataFrame for easier manipulation
df = pd.DataFrame([{
    "ID": c.capa_number,
    "Title": c.title,
    "Status": c.status,
    "Risk Level": c.risk_level,
    "RPN": c.rpn,
    "Due Date": c.due_date,
    "Product Area": c.product_area,
    "Created At": c.created_at
} for c in capas])

# ── KPI Metrics ───────────────────────────────────────────────────────────────
total_capas = len(df)
open_capas = len(df[df["Status"] != "Closed"])
overdue_count = len(overdue)
avg_rpn = df["RPN"].mean()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total CAPAs", total_capas)
m2.metric("Open CAPAs", open_capas, delta_color="inverse")
m3.metric("Overdue", overdue_count, delta=-overdue_count, delta_color="inverse" if overdue_count > 0 else "off")
m4.metric("Average RPN", f"{avg_rpn:.1f}")

st.markdown("---")

# ── Visualizations ────────────────────────────────────────────────────────────
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Workflow Status Breakdown")
    fig_status = px.pie(
        df, names="Status", 
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_status.update_layout(margin=dict(t=0, b=0, l=0, r=0))
    st.plotly_chart(fig_status, use_container_width=True)

with col_right:
    st.subheader("Risk Profile Distribution")
    # Sort order for risk levels
    risk_order = ["Low", "Medium", "High", "Critical"]
    df["Risk Order"] = df["Risk Level"].apply(lambda x: risk_order.index(x))
    risk_counts = df.groupby("Risk Level").size().reindex(risk_order).fillna(0).reset_index(name="count")
    
    fig_risk = px.bar(
        risk_counts, x="Risk Level", y="count",
        color="Risk Level",
        color_discrete_map=RISK_COLOURS,
        category_orders={"Risk Level": risk_order}
    )
    fig_risk.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0))
    st.plotly_chart(fig_risk, use_container_width=True)

# ── Recent Activity ───────────────────────────────────────────────────────────
st.subheader("Recent CAPA Activity")
st.dataframe(
    df[["ID", "Title", "Status", "Risk Level", "RPN", "Due Date"]].head(10),
    use_container_width=True,
    hide_index=True
)

st.markdown("---")
with st.expander("ℹ️ About these metrics"):
    st.write("""
    - **RPN (Risk Priority Number)**: Calculated as Severity × Occurrence × Detection.
    - **Overdue**: CAPAs that are not strictly 'Closed' and have a past Due Date.
    - **Standards Control**: Data is pulled directly from the SQL database with full audit trail synchronization.
    """)
