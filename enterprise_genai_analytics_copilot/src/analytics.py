import duckdb

def connect():
    return duckdb.connect("analytics.duckdb", read_only=True)

def kpi_summary():
    c = connect()
    try:
        return {
            "transactions": c.execute("SELECT COUNT(*) n, ROUND(SUM(amount),2) total_value, ROUND(100.0*COUNT(*) FILTER(WHERE status='Success')/COUNT(*),2) success_pct FROM transactions").fetchdf(),
            "tickets": c.execute("SELECT COUNT(*) n, ROUND(100.0*AVG(sla_breached),2) breach_pct, ROUND(AVG(resolution_hours),2) avg_resolution_hours FROM support_tickets WHERE status='Resolved'").fetchdf(),
            "workforce": c.execute("SELECT COUNT(*) n, ROUND(100.0*COUNT(*) FILTER(WHERE attendance_status='Absent')/COUNT(*),2) absence_pct, ROUND(AVG(hours_worked),2) avg_hours FROM workforce_attendance").fetchdf()
        }
    finally:
        c.close()
