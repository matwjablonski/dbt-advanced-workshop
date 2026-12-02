#!/usr/bin/env python3
"""Load deterministic workshop batches into the local DuckDB source schema."""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

import duckdb


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATABASE = PROJECT_DIR / "retail.duckdb"
BATCHES_DIR = PROJECT_DIR / "data" / "batches"
TABLE_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\.[A-Za-z_][A-Za-z0-9_]*\Z")

# Column order is also the CSV contract. Keep raw values close to the source.
TABLES = {
    "customers": (
        "customer_id INTEGER PRIMARY KEY, customer_segment VARCHAR, "
        "status VARCHAR, updated_at TIMESTAMP"
    ),
    "products": (
        "product_id VARCHAR PRIMARY KEY, product_name VARCHAR, category VARCHAR, "
        "list_price DECIMAL(12, 2), updated_at TIMESTAMP"
    ),
    "orders": (
        "order_id INTEGER PRIMARY KEY, customer_id INTEGER, created_at TIMESTAMP, "
        "status VARCHAR, total_amount DECIMAL(12, 2), updated_at TIMESTAMP, "
        "ingested_at TIMESTAMP"
    ),
    "order_items": (
        "item_id VARCHAR PRIMARY KEY, order_id INTEGER, product_id VARCHAR, "
        "quantity INTEGER, unit_price DECIMAL(12, 2)"
    ),
    "payments": (
        "payment_id VARCHAR PRIMARY KEY, order_id INTEGER, amount DECIMAL(12, 2), "
        "status VARCHAR, paid_at TIMESTAMP, updated_at TIMESTAMP"
    ),
    "returns": (
        "return_id VARCHAR PRIMARY KEY, order_id INTEGER, amount DECIMAL(12, 2), "
        "status VARCHAR, processed_at TIMESTAMP"
    ),
}


def reset():
    # This path is fixed inside the project; never delete a caller-supplied path.
    for path in (DATABASE, Path(str(DATABASE) + ".wal")):
        if path.exists():
            path.unlink()

    with duckdb.connect(str(DATABASE)) as connection:
        connection.execute("CREATE SCHEMA raw")
        for table, columns in TABLES.items():
            connection.execute(f"CREATE TABLE raw.{table} ({columns})")
        connection.execute(
            "CREATE TABLE raw._applied_batches "
            "(batch_name VARCHAR PRIMARY KEY, sha256 VARCHAR NOT NULL, applied_at TIMESTAMP DEFAULT current_timestamp)"
        )
    print(f"Created empty database: {DATABASE}")


def batch_files(batch_dir):
    manifest_path = batch_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    tables = manifest["tables"]
    if not isinstance(tables, list) or not tables or len(tables) != len(set(tables)):
        raise ValueError("The manifest must contain a nonempty list of unique tables.")
    if any(table not in TABLES for table in tables):
        raise ValueError("The manifest names an unknown table.")
    files = [manifest_path] + [batch_dir / f"{table}.csv" for table in tables]
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.name.encode("utf-8"))
        digest.update(path.read_bytes())
    return tables, digest.hexdigest()


def load_table(connection, table, path):
    expected = [row[0] for row in connection.execute(
        "SELECT column_name FROM information_schema.columns "
        "WHERE table_schema = 'raw' AND table_name = ? ORDER BY ordinal_position",
        [table],
    ).fetchall()]
    with path.open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != expected:
            raise ValueError(f"Invalid columns in {path.name}: {reader.fieldnames}")
        rows = [tuple(row[column] or None for column in expected) for row in reader]
    if not rows:
        raise ValueError(f"Empty data file: {path.name}")

    columns = ", ".join(expected)
    placeholders = ", ".join("?" for _ in expected)
    updates = ", ".join(f"{name} = excluded.{name}" for name in expected[1:])
    connection.executemany(
        f"INSERT INTO raw.{table} ({columns}) VALUES ({placeholders}) "
        f"ON CONFLICT ({expected[0]}) DO UPDATE SET {updates}",
        rows,
    )
    print(f"  {table}: {len(rows)} rows")


def apply(batch_name):
    batch_dir = BATCHES_DIR / batch_name
    if batch_name != batch_dir.name or not batch_dir.is_dir():
        raise ValueError(f"Unknown data batch: {batch_name}")
    if not DATABASE.exists():
        raise ValueError("Run this first: python scripts/data.py reset")

    tables, checksum = batch_files(batch_dir)
    with duckdb.connect(str(DATABASE)) as connection:
        connection.execute("BEGIN TRANSACTION")
        try:
            previous = connection.execute(
                "SELECT sha256 FROM raw._applied_batches WHERE batch_name = ?", [batch_name]
            ).fetchone()
            if previous:
                if previous[0] != checksum:
                    raise ValueError("This batch changed after being applied; run reset.")
                connection.execute("ROLLBACK")
                print(f"Batch {batch_name} has already been applied; no changes.")
                return

            earlier = [path.name for path in sorted(BATCHES_DIR.iterdir())
                       if path.is_dir() and path.name < batch_name]
            missing = connection.execute(
                "SELECT batch_name FROM raw._applied_batches"
            ).fetchall()
            applied = {row[0] for row in missing}
            if any(name not in applied for name in earlier):
                raise ValueError("Apply earlier data batches first.")

            for table in tables:
                # Day-one databases predate the returns exercise. Add only its
                # new source table here so existing models and snapshots survive.
                if table == "returns":
                    connection.execute(f"CREATE TABLE IF NOT EXISTS raw.returns ({TABLES['returns']})")
                load_table(connection, table, batch_dir / f"{table}.csv")
            connection.execute(
                "INSERT INTO raw._applied_batches (batch_name, sha256) VALUES (?, ?)",
                [batch_name, checksum],
            )
            connection.execute("COMMIT")
        except Exception:
            connection.execute("ROLLBACK")
            raise
    print(f"Applied batch {batch_name}.")


def read_table(table_name):
    """Print rows from a schema-qualified table or view without changing the database."""
    if not TABLE_NAME.fullmatch(table_name):
        raise ValueError("Use a schema-qualified name, e.g. raw.orders or main.fct_orders.")
    if not DATABASE.exists():
        raise ValueError("Run this first: python scripts/data.py reset")

    schema, table = table_name.split(".")
    with duckdb.connect(str(DATABASE), read_only=True) as connection:
        result = connection.execute(f'SELECT * FROM "{schema}"."{table}"')
        print(" | ".join(column[0] for column in result.description))
        for row in result.fetchall():
            print(" | ".join(str(value) if value is not None else "NULL" for value in row))


def show_queries(queries):
    """Display one or more SQL query results from the local database."""
    if not DATABASE.exists():
        raise ValueError("Run this first: python scripts/data.py reset")

    with duckdb.connect(str(DATABASE), read_only=True) as connection:
        for query in queries:
            connection.sql(query).show()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("reset", help="recreate an empty local database")
    apply_command = commands.add_parser("apply", help="apply a data batch")
    apply_command.add_argument("batch", help="batch directory name, e.g. 01-module-1")
    read_command = commands.add_parser("read", help="read a table or view from the local database")
    read_command.add_argument("table", help="schema-qualified name, e.g. raw.orders")
    query_command = commands.add_parser("query", help="display one or more SQL query results")
    query_command.add_argument("sql", nargs="+", help="SQL query to run against the local database")
    args = parser.parse_args()
    try:
        if args.command == "reset":
            reset()
        elif args.command == "apply":
            apply(args.batch)
        elif args.command == "read":
            read_table(args.table)
        else:
            show_queries(args.sql)
    except (duckdb.Error, OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
