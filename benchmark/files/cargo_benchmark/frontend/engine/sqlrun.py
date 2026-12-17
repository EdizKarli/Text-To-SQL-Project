"""Run one SQL query on a benchmark database, read-only, and record which tables and columns it reads.

Three locks keep the databases safe: the file is opened read-only (mode=ro), an SQLite authorizer allows only
reading (any write, PRAGMA or ATTACH is refused while the query is prepared), and a timeout stops runaway queries.
The authorizer also reports every table and column the query reads, which the plan 1 training export needs.
"""
import functools
import os
import pathlib
import sqlite3
import time

from . import config

_ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION,
            getattr(sqlite3, "SQLITE_RECURSIVE", 33)}


def db_path(variant):
    if variant not in config.VARIANTS:
        raise ValueError(f"unknown schema: {variant}")
    return os.path.join(config.ROOT, "databases", f"cargo_{variant}.db")


def _connect(variant):
    uri = pathlib.Path(db_path(variant)).resolve().as_uri() + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def run(variant, sql, strict=False, timeout=None):
    """Run sql on the variant's database.

    strict=False (the model's SQL): only the first statement runs, exactly as evaluation/evaluate.py does it.
    strict=True (a person's fixed SQL): the text must be exactly one statement.

    Returns a dict: status ('ok', 'error', 'timeout', 'blocked', 'empty_sql'), error, columns, rows (all rows, as
    tuples), row_count, ms, tables and columns_read (sorted lists of what the query reads).
    """
    timeout = config.SQL_TIMEOUT if timeout is None else timeout
    text = (sql or "").strip()
    if not strict:
        text = text.rstrip(";").split(";")[0]
    text = text.strip().rstrip(";").strip()
    out = {"status": "ok", "error": None, "columns": [], "rows": [], "row_count": None, "ms": 0.0,
           "tables": [], "columns_read": []}
    if not text:
        return dict(out, status="empty_sql", error="there is no SQL")
    reads = set()
    denied = []

    def authorizer(action, arg1, arg2, dbname, source):
        if action == sqlite3.SQLITE_READ:
            reads.add((arg1 or "", arg2 or ""))
        if action in _ALLOWED:
            return sqlite3.SQLITE_OK
        denied.append(action)
        return sqlite3.SQLITE_DENY

    con = _connect(variant)
    start = time.time()
    con.set_progress_handler(lambda: 1 if time.time() - start > timeout else 0, 10000)
    con.set_authorizer(authorizer)
    try:
        cur = con.execute(text)
        rows = cur.fetchmany(config.MAX_ROWS + 1)
        if len(rows) > config.MAX_ROWS:
            return dict(out, status="error", error=f"the result has more than {config.MAX_ROWS:,} rows",
                        ms=_ms(start))
        out.update(columns=[d[0] for d in cur.description or []], rows=rows, row_count=len(rows))
    except sqlite3.ProgrammingError as e:              # e.g. "You can only execute one statement at a time."
        return dict(out, status="error", error=_one_statement_message(e), ms=_ms(start))
    except sqlite3.OperationalError as e:
        if "interrupted" in str(e):
            return dict(out, status="timeout", error=f"stopped after {timeout} s", ms=_ms(start))
        return dict(out, status="error", error=str(e), ms=_ms(start))
    except sqlite3.DatabaseError as e:
        if denied or "not authorized" in str(e):
            return dict(out, status="blocked", error="only reading queries (SELECT or WITH ... SELECT) are allowed",
                        ms=_ms(start))
        return dict(out, status="error", error=str(e), ms=_ms(start))
    except Exception as e:  # noqa: BLE001  (any other failure is reported, never raised)
        return dict(out, status="error", error=f"{type(e).__name__}: {e}", ms=_ms(start))
    finally:
        con.close()
    real = set(table_names(variant))
    out["tables"] = sorted({t for t, _ in reads if t in real})
    out["columns_read"] = sorted({f"{t}.{c}" for t, c in reads if t in real and c})
    out["ms"] = _ms(start)
    return out


def _ms(start):
    return round((time.time() - start) * 1000, 1)


def _one_statement_message(e):
    if "one statement" in str(e):
        return "write exactly one query (there is more than one statement)"
    return str(e)


def same_result(a, b):
    """True when two run() results hold the same rows, compared the way the EX score compares them."""
    import evaluate  # evaluation/evaluate.py
    if not a or not b or a.get("status") != "ok" or b.get("status") != "ok":
        return False
    return evaluate.same_relaxed(list(a["rows"]), list(b["rows"]))


def preview(result, n=None):
    """A JSON-safe copy of a run() result with only the first rows, for storing and showing."""
    if not result:
        return None
    n = config.PREVIEW_ROWS if n is None else n
    rows = [[_cell(v) for v in r] for r in (result.get("rows") or [])[:n]]
    return {"status": result.get("status"), "error": result.get("error"), "columns": result.get("columns") or [],
            "rows": rows, "row_count": result.get("row_count"), "ms": result.get("ms"),
            "tables": result.get("tables") or []}


def _cell(v):
    if isinstance(v, bytes):
        return "0x" + v.hex()
    if isinstance(v, float) and (v != v or v in (float("inf"), float("-inf"))):
        return str(v)
    return v


@functools.lru_cache(maxsize=None)
def table_names(variant):
    con = _connect(variant)
    try:
        return tuple(t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY rowid"))
    finally:
        con.close()


@functools.lru_cache(maxsize=None)
def schema_overview(variant):
    """[(table, [column, ...]), ...] in schema order, for the list of tables on the Ask page."""
    con = _connect(variant)
    try:
        return tuple((t, tuple(r[1] for r in con.execute(f"PRAGMA table_info({t})"))) for t in table_names(variant))
    finally:
        con.close()
