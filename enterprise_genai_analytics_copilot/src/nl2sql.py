"""Natural-language-to-SQL prototype with conservative validation."""
import os
import duckdb
from dotenv import load_dotenv
from openai import OpenAI
from src.sql_guard import validate_select

load_dotenv()
SCHEMA = """transactions(transaction_id, customer_id, transaction_date, channel, transaction_type, amount, status, region, is_anomaly)
support_tickets(ticket_id, created_at, customer_id, category, priority, team, status, sla_hours, region, resolution_hours, sla_breached)
workforce_attendance(employee_id, attendance_date, department, team, region, attendance_status, hours_worked, overtime_hours)"""

def ask_sql(question):
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("Set OPENAI_API_KEY in .env to use the SQL copilot.")
    client = OpenAI()
    prompt = f"""Generate exactly one read-only DuckDB SQL query.
Use only these tables and columns: {SCHEMA}
Return SQL only, without markdown. Prefer explicit columns and include LIMIT 100.
Question: {question}"""
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    proposed = response.choices[0].message.content.strip().replace("```sql", "").replace("```", "").strip()
    safe_sql = validate_select(proposed)
    con = duckdb.connect("analytics.duckdb", read_only=True)
    try:
        return con.execute(safe_sql).fetchdf()
    finally:
        con.close()
