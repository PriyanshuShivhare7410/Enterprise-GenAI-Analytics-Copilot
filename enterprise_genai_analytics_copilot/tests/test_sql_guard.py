import pytest
from src.sql_guard import validate_select

def test_select_allowed():
    assert validate_select("SELECT count(*) FROM transactions").startswith("SELECT")

def test_cte_allowed():
    assert validate_select("WITH t AS (SELECT * FROM support_tickets) SELECT * FROM t").startswith("WITH")

@pytest.mark.parametrize("sql", [
    "DELETE FROM transactions",
    "DROP TABLE transactions",
    "SELECT * FROM other_table",
    "SELECT * FROM transactions; DROP TABLE transactions",
])
def test_unsafe_queries_rejected(sql):
    with pytest.raises(ValueError):
        validate_select(sql)
