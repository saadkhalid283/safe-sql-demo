"""Create a small synthetic database."""
import sqlite3


def create(path: str) -> None:
    connection = sqlite3.connect(path)
    with connection:
        connection.executescript("""
            DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS secrets;
            CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
            CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);
            CREATE TABLE secrets (token TEXT);
            INSERT INTO customers VALUES (1, 'Acme Example'), (2, 'Globex Example');
            INSERT INTO secrets VALUES ('not-for-you');
        """)
        connection.executemany("INSERT INTO orders (customer_id, amount) VALUES (?, ?)",
                               [(1 + i % 2, 10.0 + i) for i in range(250)])
    connection.close()
