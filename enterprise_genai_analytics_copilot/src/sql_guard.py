"""Conservative SQL safety checks for the demo copilot.
This is a learning guard, not a substitute for database permissions or a security review.
"""
import re

ALLOWED_TABLES = {"transactions", "support_tickets", "workforce_attendance"}
BLOCKED = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|COPY|ATTACH|DETACH|EXPORT|IMPORT|INSTALL|LOAD|CALL|PRAGMA|SET|RESET|TRUNCATE|MERGE|GRANT|REVOKE)\b",
    re.IGNORECASE,
)

def validate_select(sql: str) -> str:
    if not sql or not sql.strip():
        raise ValueError("Empty SQL query.")
    cleaned = sql.strip().rstrip(";").strip()
    if ";" in cleaned:
        raise ValueError("Only one SQL statement is allowed.")
    if BLOCKED.search(cleaned):
        raise ValueError("Blocked SQL operation detected.")
    if not re.match(r"^(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        raise ValueError("Only SELECT queries or read-only CTE queries are allowed.")

    # Treat named CTEs as query-local aliases, not physical tables.
    cte_names = {
        name.lower()
        for name in re.findall(
            r"(?:\bWITH\b(?:\s+RECURSIVE)?|,)\s*([A-Za-z_][A-Za-z0-9_]*)\s+AS\s*\(",
            cleaned,
            re.IGNORECASE,
        )
    }
    refs = re.findall(
        r"\b(?:FROM|JOIN)\s+([A-Za-z_][A-Za-z0-9_]*)",
        cleaned,
        re.IGNORECASE,
    )
    if not refs:
        raise ValueError("Query must read from an approved dataset table.")
    bad = {name.lower() for name in refs} - ALLOWED_TABLES - cte_names
    if bad:
        raise ValueError(f"Unapproved table(s): {', '.join(sorted(bad))}")
    if not re.search(r"\bLIMIT\s+\d+\b", cleaned, re.IGNORECASE):
        cleaned += " LIMIT 100"
    return cleaned
