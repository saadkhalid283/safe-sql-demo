import sqlite3

import pytest

from safesql import ROW_CAP, Rejected, run
from sample import create


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "test.db")
    create(path)
    return path


def test_select_runs_and_shows_its_sql(db):
    sql, rows = run(db, "select count(*) from orders")
    assert rows == [(250,)] and sql.upper().startswith("SELECT")


def test_common_table_expression_is_allowed(db):
    assert run(db, "WITH big AS (SELECT * FROM orders WHERE amount > 100) SELECT COUNT(*) FROM big")[1]


@pytest.mark.parametrize("sql", [
    "DELETE FROM orders",
    "DROP TABLE orders",
    "UPDATE orders SET amount = 0",
    "PRAGMA table_info(orders)",
    "ATTACH DATABASE 'x.db' AS x",
    "SELECT 1; DELETE FROM orders",
    "SELECT * FROM secrets",
    "SELECT * FROM sqlite_master",
    "SELECT * FROM main.orders",
    "SELECT * FROM orders WHERE id IN (SELECT token FROM secrets)",
    "WITH secrets AS (SELECT * FROM secrets) SELECT * FROM secrets",
    "not sql at all (",
])
def test_unsafe_queries_are_rejected(db, sql):
    with pytest.raises(Rejected):
        run(db, sql)
    with sqlite3.connect(db) as check:
        assert check.execute("SELECT COUNT(*) FROM orders").fetchone() == (250,)


def test_rows_are_capped(db):
    assert len(run(db, "SELECT * FROM orders")[1]) == ROW_CAP


def test_slow_queries_are_stopped(db):
    slow = "SELECT COUNT(*) FROM orders a, orders b, orders c, orders d"
    with pytest.raises(Rejected, match="interrupted"):
        run(db, slow, timeout=0.05)
