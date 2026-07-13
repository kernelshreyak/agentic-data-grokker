#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import duckdb
import pandas as pd


def slugify(value: str) -> str:
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return value.strip("_") or "table"


def register_path(conn: duckdb.DuckDBPyConnection, path: Path) -> list[str]:
    tables: list[str] = []
    base_name = slugify(path.stem)
    suffix = path.suffix.lower()

    if suffix == ".csv":
        conn.execute(f"CREATE OR REPLACE VIEW {base_name} AS SELECT * FROM read_csv_auto(?)", [str(path)])
        tables.append(base_name)
    elif suffix == ".tsv":
        conn.execute(
            f"CREATE OR REPLACE VIEW {base_name} AS SELECT * FROM read_csv_auto(?, delim='\\t')",
            [str(path)],
        )
        tables.append(base_name)
    elif suffix in {".xlsx", ".xlsm", ".xls"}:
        workbook = pd.ExcelFile(path)
        for sheet_name in workbook.sheet_names:
            table_name = f"{base_name}__{slugify(sheet_name)}"
            df = pd.read_excel(path, sheet_name=sheet_name)
            conn.register(table_name, df)
            tables.append(table_name)
    elif suffix == ".json":
        conn.execute(f"CREATE OR REPLACE VIEW {base_name} AS SELECT * FROM read_json_auto(?)", [str(path)])
        tables.append(base_name)
    else:
        raise ValueError(f"Unsupported tabular file: {path}")
    return tables


def render_result(df: pd.DataFrame, output: str) -> str:
    if output == "json":
        return df.to_json(orient="records", indent=2)
    if output == "csv":
        return df.to_csv(index=False)
    return df.to_markdown(index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run SQL over tabular files with DuckDB.")
    parser.add_argument("paths", nargs="+", help="CSV/XLSX/TSV/JSON files to register")
    parser.add_argument("--sql", required=True, help="SQL query to execute")
    parser.add_argument("--output", choices=["markdown", "json", "csv"], default="markdown")
    parser.add_argument("--limit", type=int, default=200, help="Max rows to print")
    parser.add_argument("--list-tables", action="store_true", help="Only list registered tables")
    args = parser.parse_args()

    conn = duckdb.connect()
    registered: dict[str, str] = {}

    for raw_path in args.paths:
        path = Path(raw_path).expanduser().resolve()
        table_names = register_path(conn, path)
        for table_name in table_names:
            registered[table_name] = str(path)

    if args.list_tables:
        print(json.dumps(registered, indent=2))
        return

    sql = args.sql.strip().rstrip(";")
    wrapped_sql = f"SELECT * FROM ({sql}) AS query_result LIMIT {args.limit}"
    df = conn.execute(wrapped_sql).df()
    print(render_result(df, args.output))


if __name__ == "__main__":
    main()
