"""Local Ollama-powered natural-language-to-SQL for DuckDB."""
import os
import re

import duckdb
import requests
from dotenv import load_dotenv

from src.sql_guard import validate_select

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5:1.5b")

SCHEMA = """transactions(
    transaction_id, customer_id, transaction_date, channel,
    transaction_type, amount, currency, status, region, is_anomaly
)
support_tickets(
    ticket_id, created_at, customer_id, category, priority, team,
    status, sla_hours, region, resolution_hours, resolved_at, sla_breached
)
workforce_attendance(
    employee_id, attendance_date, department, team, region,
    attendance_status, hours_worked, overtime_hours
)"""

def _ollama_chat(prompt: str) -> str:
    """Call the local Ollama chat endpoint; no cloud API key is used."""
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_CHAT_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a careful DuckDB SQL assistant. "
                            "Use only the supplied schema. Never invent table or column names. "
                            "Return exactly one read-only SQL statement and no markdown."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
                "options": {"temperature": 0},
            },
            timeout=180,
        )
        response.raise_for_status()
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama at localhost:11434. Open the Ollama desktop app "
            "and confirm that it is running, then retry."
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise RuntimeError(
            "Ollama did not respond within 180 seconds. Retry once the model has loaded."
        ) from exc
    except requests.exceptions.HTTPError as exc:
        detail = exc.response.text[:500] if exc.response is not None else str(exc)
        raise RuntimeError(f"Ollama returned an error: {detail}") from exc

    data = response.json()
    content = data.get("message", {}).get("content", "")
    if not content.strip():
        raise RuntimeError("Ollama returned an empty response.")
    return content.strip()

def generate_sql(question: str) -> str:
    """Generate and validate a single read-only DuckDB query."""
    if not question or not question.strip():
        raise ValueError("Please enter a business question.")

    prompt = f"""Translate the user's business question into one DuckDB SQL query.

Database schema:
{SCHEMA}

Important data facts:
- transactions.transaction_date contains dates from 2024 through 2025.
- support_tickets.created_at contains ticket creation timestamps.
- workforce_attendance.attendance_date contains attendance dates.
- Use the exact column names shown above.
- Use DuckDB syntax. For month labels, use STRFTIME(date_column, '%Y-%m')
  or DATE_TRUNC('month', date_column).
- Do not invent a date filter. Only add a date filter when the user explicitly asks
  for a date range, and then use dates that are present in the dataset.
- Use SUM(amount) for transaction value/volume when the question asks for value.
- Include LIMIT 100 unless the query is a simple aggregate.
- Return SQL only. Do not include an explanation, markdown fences, or multiple statements.

User question:
{question}
"""
    proposed = _ollama_chat(prompt)
    proposed = re.sub(r"^\s*```(?:sql)?\s*|\s*```\s*$", "", proposed, flags=re.IGNORECASE)
    proposed = proposed.strip()
    return validate_select(proposed)

def ask_sql_with_query(question: str):
    """Return both the executed DataFrame and the validated SQL for the UI."""
    safe_sql = generate_sql(question)
    con = duckdb.connect("analytics.duckdb", read_only=True)
    try:
        df = con.execute(safe_sql).fetchdf()
        return df, safe_sql
    except Exception as exc:
        raise RuntimeError(
            f"The generated SQL passed the safety check but DuckDB could not execute it: {exc}"
        ) from exc
    finally:
        con.close()

def ask_sql(question: str):
    """Backward-compatible helper returning only the query result DataFrame."""
    df, _ = ask_sql_with_query(question)
    return df
