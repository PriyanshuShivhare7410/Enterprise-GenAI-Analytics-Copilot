"""Load generated CSV files into a local DuckDB analytical database."""
import duckdb

con = duckdb.connect("analytics.duckdb")
try:
    for table, file in [
        ("transactions", "data/transactions.csv"),
        ("support_tickets", "data/support_tickets.csv"),
        ("workforce_attendance", "data/workforce_attendance.csv"),
    ]:
        con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_csv_auto(?)", [file])
    print(con.execute("SHOW TABLES").fetchdf())
    print("DuckDB database created: analytics.duckdb")
finally:
    con.close()
