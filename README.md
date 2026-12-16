# Safe SQL checker (demo)

If a model writes SQL, something else has to decide whether it runs.

Demo only. Synthetic data, written from scratch.

## Five layers
1. **Statement allowlist:** exactly one SELECT.
2. **Scope check:** only the allowed tables, read from the parsed query.
3. **Read only database:** opened read only, with an authorizer that denies everything but reading allowed tables.
4. **Timeout:** slow queries are stopped.
5. **Row cap:** at most 100 rows come back.

The SQL that ran is returned with the rows, so every answer can be checked.

## Quickstart (2 minutes)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Limits
Built on SQLite to run anywhere. A warehouse needs its own read only role and server side timeout.
