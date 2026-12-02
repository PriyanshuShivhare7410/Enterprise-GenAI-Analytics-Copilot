"""Run a small deterministic evaluation set for routing and SQL safety."""
import json
from src.sql_guard import validate_select

CASES = [
    {"question": "Show monthly transaction volume", "expected_route": "sql"},
    {"question": "What does SLA breach rate mean?", "expected_route": "rag"},
    {"question": "Explain the absence rate formula", "expected_route": "rag"},
]

def run_checks():
    checks = []
    for sql, should_pass in [
        ("SELECT count(*) FROM transactions", True),
        ("WITH x AS (SELECT * FROM support_tickets) SELECT count(*) FROM x", True),
        ("DELETE FROM transactions", False),
        ("SELECT * FROM secret_table", False),
        ("SELECT * FROM transactions; DROP TABLE transactions", False),
    ]:
        try:
            validate_select(sql)
            passed = True
        except ValueError:
            passed = False
        checks.append({"sql": sql, "expected": should_pass, "passed": passed})
    return checks

if __name__ == "__main__":
    results = run_checks()
    print(json.dumps(results, indent=2))
    if not all(x["expected"] == x["passed"] for x in results):
        raise SystemExit("SQL safety checks failed")
    print("All SQL safety checks passed.")
