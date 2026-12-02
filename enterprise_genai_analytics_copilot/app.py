import streamlit as st, pandas as pd, plotly.express as px, duckdb
from src.analytics import kpi_summary
from src.nl2sql import ask_sql
from src.rag import answer

st.set_page_config(page_title="Enterprise GenAI Analytics Copilot", layout="wide")
st.title("Enterprise GenAI Analytics Copilot")
st.caption("Synthetic banking, support operations and workforce data | Learning project")

try:
    k = kpi_summary()
    a, b, c = st.columns(3)
    a.metric("Transactions", f"{int(k['transactions'].iloc[0]['n']):,}")
    b.metric("Resolved-ticket SLA breach", f"{k['tickets'].iloc[0]['breach_pct']}%")
    c.metric("Workforce absence rate", f"{k['workforce'].iloc[0]['absence_pct']}%")
except Exception:
    st.warning("First run: generate data and run python src/ingest.py")

tab1, tab2, tab3 = st.tabs(["SQL Copilot", "KPI Knowledge Assistant (RAG)", "Explore Data"])
with tab1:
    q = st.text_input("Ask a business question", "Show monthly transaction volume by channel")
    if st.button("Generate SQL & run"):
        try:
            st.dataframe(ask_sql(q), use_container_width=True)
        except Exception as e:
            st.error(str(e))
with tab2:
    q2 = st.text_input("Ask about KPI definitions", "How is SLA breach rate calculated?")
    if st.button("Ask knowledge assistant"):
        try:
            st.write(answer(q2))
        except Exception as e:
            st.error(str(e))
with tab3:
    table = st.selectbox("Dataset", ["transactions", "support_tickets", "workforce_attendance"])
    con = duckdb.connect("analytics.duckdb", read_only=True)
    try:
        df = con.execute(f"SELECT * FROM {table} LIMIT 5000").fetchdf()
    finally:
        con.close()
    st.dataframe(df, use_container_width=True)
    if table == "transactions":
        st.plotly_chart(px.histogram(df, x="channel", color="status", title="Transactions by channel and status"), use_container_width=True)
    elif table == "support_tickets":
        st.plotly_chart(px.histogram(df, x="category", color="priority", title="Tickets by category and priority"), use_container_width=True)
    else:
        st.plotly_chart(px.histogram(df, x="attendance_status", title="Attendance status distribution"), use_container_width=True)
