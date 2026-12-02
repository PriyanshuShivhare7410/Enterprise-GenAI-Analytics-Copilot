"""Generate reproducible synthetic datasets. Run from project root: python src/generate_data.py"""
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path("data")
OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(42)
n_tx, n_tickets, n_staff = 60000, 25000, 15000
start = pd.Timestamp("2024-01-01")

def dates(n):
    return start + pd.to_timedelta(rng.integers(0, 730, n), unit="D")

customers = [f"CUST{i:06d}" for i in range(1, 12001)]
tx = pd.DataFrame({
    "transaction_id": [f"TX{i:07d}" for i in range(1, n_tx + 1)],
    "customer_id": rng.choice(customers, n_tx),
    "transaction_date": dates(n_tx),
    "channel": rng.choice(["Mobile", "Web", "ATM", "Branch", "POS"], n_tx),
    "transaction_type": rng.choice(["Transfer", "Payment", "Withdrawal", "Deposit", "Purchase"], n_tx),
    "amount": np.round(rng.lognormal(7.2, .9, n_tx), 2),
    "currency": "INR",
    "status": rng.choice(["Success", "Failed", "Pending"], n_tx, p=[.94, .045, .015]),
    "region": rng.choice(["North", "South", "East", "West", "Central"], n_tx)
})
tx["is_anomaly"] = ((tx.amount > tx.amount.quantile(.995)) | ((tx.status == "Failed") & (tx.amount > 5000))).astype(int)
t = pd.DataFrame({
    "ticket_id": [f"TKT{i:07d}" for i in range(1, n_tickets + 1)],
    "created_at": dates(n_tickets),
    "customer_id": rng.choice(customers, n_tickets),
    "category": rng.choice(["Payments", "Login", "Cards", "Loans", "Account", "Mobile App"], n_tickets),
    "priority": rng.choice(["P1", "P2", "P3", "P4"], n_tickets),
    "team": rng.choice(["L1 Support", "L2 Support", "Payments Ops", "Digital Ops", "Cards Ops"], n_tickets),
    "status": rng.choice(["Resolved", "Open", "In Progress", "Pending Customer"], n_tickets),
    "sla_hours": rng.choice([4, 8, 24, 48, 72], n_tickets),
    "region": rng.choice(["North", "South", "East", "West", "Central"], n_tickets)
})
t["resolution_hours"] = np.round(rng.lognormal(2.2, .8, n_tickets), 2)
t["resolved_at"] = t.created_at + pd.to_timedelta(t.resolution_hours, unit="h")
t.loc[t.status != "Resolved", "resolved_at"] = pd.NaT
t["sla_breached"] = ((t.status == "Resolved") & (t.resolution_hours > t.sla_hours)).astype(int)
w = pd.DataFrame({
    "employee_id": [f"EMP{i:06d}" for i in range(1, n_staff + 1)],
    "attendance_date": dates(n_staff),
    "department": rng.choice(["Customer Support", "Payments", "Operations", "Technology", "Risk"], n_staff),
    "team": rng.choice(["L1 Support", "L2 Support", "Payments Ops", "Digital Ops", "Cards Ops"], n_staff),
    "region": rng.choice(["North", "South", "East", "West", "Central"], n_staff),
    "attendance_status": rng.choice(["Present", "Absent", "Late", "Work From Home"], n_staff),
    "hours_worked": np.round(np.clip(rng.normal(8.2, 1.1, n_staff), 0, 12), 2),
    "overtime_hours": np.round(np.clip(rng.normal(.6, .9, n_staff), 0, 5), 2)
})
tx.to_csv(OUT / "transactions.csv", index=False)
t.to_csv(OUT / "support_tickets.csv", index=False)
w.to_csv(OUT / "workforce_attendance.csv", index=False)
print("Generated 100,000 records across 3 datasets.")
