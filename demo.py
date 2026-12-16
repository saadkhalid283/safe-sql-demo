from safesql import Rejected, run
from sample import create

create("demo.db")
for sql in ("SELECT name, SUM(amount) FROM orders JOIN customers ON customers.id = customer_id GROUP BY name",
            "DELETE FROM orders",
            "SELECT * FROM secrets"):
    try:
        shown, rows = run("demo.db", sql)
        print("OK      ", shown, rows)
    except Rejected as reason:
        print("REJECTED", sql, "|", reason)
