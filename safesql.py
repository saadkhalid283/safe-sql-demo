"""Run model written SQL behind independent safety layers."""
import sqlite3
import time
from typing import List, Tuple

import sqlglot
from sqlglot import exp

ALLOWED_TABLES = {"orders", "customers"}
ROW_CAP = 100
TIMEOUT_SECONDS = 2.0


class Rejected(Exception):
    """The query was refused."""


def validate(sql: str) -> str:
    """Layers 1 and 2: one SELECT only, and only allowed tables."""
    try:
        statements = [s for s in sqlglot.parse(sql, read="sqlite") if s is not None]
    except sqlglot.errors.SqlglotError as error:
        raise Rejected("could not parse the query") from error
    if len(statements) != 1:
        raise Rejected("exactly one statement is allowed")
    tree = statements[0]
    if not isinstance(tree, (exp.Select, exp.SetOperation)):
        raise Rejected("only SELECT is allowed")
    cte_names = {cte.alias.lower() for cte in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        name = table.name.lower()
        if table.db or name not in ALLOWED_TABLES | cte_names:
            raise Rejected(f"table not allowed: {table.sql()}")
    return tree.sql(dialect="sqlite")


def _authorize(action, arg1, arg2, database, source):
    """Layer 3: the database itself refuses anything but reading."""
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION, 33):  # 33 is recursion
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_READ:
        return sqlite3.SQLITE_OK if (arg1 or "").lower() in ALLOWED_TABLES else sqlite3.SQLITE_DENY
    return sqlite3.SQLITE_DENY


def run(db_path: str, sql: str, timeout: float = TIMEOUT_SECONDS) -> Tuple[str, List[tuple]]:
    """Return the SQL that ran and at most ROW_CAP rows."""
    safe_sql = validate(sql)
    connection = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        connection.set_authorizer(_authorize)
        deadline = time.monotonic() + timeout
        # Layer 4: a non zero return from this handler stops the query.
        connection.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
        rows = connection.execute(safe_sql).fetchmany(ROW_CAP)  # Layer 5
    except sqlite3.Error as error:
        raise Rejected(str(error)) from error
    finally:
        connection.close()
    return safe_sql, rows
