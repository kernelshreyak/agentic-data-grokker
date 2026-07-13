#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from query_tabular import register_path
import duckdb


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a chart from a DuckDB query over local files.")
    parser.add_argument("paths", nargs="+", help="Tabular files to register")
    parser.add_argument("--sql", required=True, help="SQL query returning plotting columns")
    parser.add_argument("--x", required=True, help="Column for x axis")
    parser.add_argument("--y", required=True, help="Column for y axis")
    parser.add_argument("--kind", choices=["line", "bar", "scatter"], default="bar")
    parser.add_argument("--title", default="", help="Chart title")
    parser.add_argument("--output", required=True, help="Output image path")
    args = parser.parse_args()

    conn = duckdb.connect()
    for raw_path in args.paths:
        register_path(conn, Path(raw_path).expanduser().resolve())

    df = conn.execute(args.sql).df()
    if df.empty:
        raise SystemExit("Query returned no rows.")

    output_path = Path(args.output).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    ax = df.plot(kind=args.kind, x=args.x, y=args.y, figsize=(10, 6), title=args.title or None)
    ax.figure.tight_layout()
    ax.figure.savefig(output_path, dpi=180)
    plt.close(ax.figure)

    print(output_path)


if __name__ == "__main__":
    main()
