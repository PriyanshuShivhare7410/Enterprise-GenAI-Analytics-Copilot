import streamlit as st
import pandas as pd
import plotly.express as px
import duckdb

from src.analytics import kpi_summary
from src.nl2sql import ask_sql_with_query
from src.rag import answer

st.set_page_config(page_title="Enterprise GenAI Analytics Copilot", layout="wide")
st.title("Enterprise GenAI Analytics Copilot")
st.caption("Synthetic banking, support operations and workforce data | Local Ollama + DuckDB prototype")
st.info("Local AI mode: Qwen via Ollama. No OpenAI API key is required for the SQL Copilot or RAG tabs.")

try:
    k = kpi_summary()
    a, b, c = st.columns(3)
    a.metric("Transactions", f"{int(k['transactions'].iloc[0]['n']):,}")
    b.metric("Resolved-ticket SLA breach", f"{k['tickets'].iloc[0]['breach_pct']}%")
    c.metric("Workforce absence rate", f"{k['workforce'].iloc[0]['absence_pct']}%")
except Exception as exc:
    st.warning("Could not load KPI cards. Generate the data and run python src/ingest.py.")
    st.caption(str(exc))

tab1, tab2, tab3 = st.tabs(["SQL Copilot", "KPI Knowledge Assistant (RAG)", "Explore Data"])

with tab1:
    st.subheader("Ask a business question")
    q = st.text_input(
        "Business question",
        "Show monthly transaction volume by channel",
        key="sql_question",
    )
    if st.button("Generate SQL & run", key="run_sql"):
        try:
            with st.spinner("Qwen is generating SQL and DuckDB is executing it..."):
                df, generated_sql = ask_sql_with_query(q)
            st.success("SQL generated, passed the safety check, and executed successfully.")
            st.code(generated_sql, language="sql")
            st.dataframe(df, use_container_width=True)
        except Exception as exc:
            st.error(str(exc))

with tab2:
    st.subheader("Ask about KPI definitions")
    st.caption("RAG retrieves relevant KPI definitions from the local ChromaDB knowledge base.")
    q2 = st.text_input(
        "KPI question",
        "How is SLA breach rate calculated?",
        key="rag_question",
    )
    if st.button("Ask local knowledge assistant", key="run_rag"):
        try:
            with st.spinner("Retrieving local KPI context and generating an answer..."):
                response = answer(q2)
            st.markdown(response)
        except Exception as exc:
            st.error(str(exc))

with tab3:
    table = st.selectbox(
        "Dataset",
        ["transactions", "support_tickets", "workforce_attendance"],
    )
    con = duckdb.connect("analytics.duckdb", read_only=True)
    try:
        df = con.execute(f"SELECT * FROM {table} LIMIT 5000").fetchdf()
    finally:
        con.close()
    st.dataframe(df, use_container_width=True)
    if table == "transactions":
        st.plotly_chart(
            px.histogram(df, x="channel", color="status", title="Transactions by channel and status"),
            use_container_width=True,
        )
    elif table == "support_tickets":
        st.plotly_chart(
            px.histogram(df, x="category", color="priority", title="Tickets by category and priority"),
            use_container_width=True,
        )
    else:
        st.plotly_chart(
            px.histogram(df, x="attendance_status", title="Attendance status distribution"),
            use_container_width=True,
        )
