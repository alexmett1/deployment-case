"""Runs every query in sql/ against data/tickets.db and writes results/baseline.md.

Usage: python run_baseline.py   (run load_data.py first)
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from common import DB_PATH, ROOT, connect

SQL_DIR = ROOT / "sql"
OUT = ROOT / "results" / "baseline.md"

NOT_IN_DATA = (
    "This dataset has no timestamps, handling times, agent IDs or reassignment history. "
    "So handling time, backlog age and misroute rate cannot be measured from it. "
    "The cost model uses Alex's labelled assumptions for handling time instead."
)


def run_query(con: sqlite3.Connection, sql: str) -> tuple[list[str], list[tuple]]:
    cur = con.execute(sql)
    headers = [d[0] for d in cur.description]
    return headers, [tuple(r) for r in cur.fetchall()]


def to_markdown(headers: list[str], rows: list[tuple]) -> str:
    def fmt(v: object) -> str:
        if isinstance(v, int):
            return f"{v:,}"
        return "" if v is None else str(v)

    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)


def title_of(path: Path) -> str:
    first = path.read_text(encoding="utf-8").splitlines()[0]
    return first.removeprefix("--").strip()


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit("data/tickets.db not found. Run: python load_data.py")
    con = connect()
    total = con.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    parts = [
        "# Baseline: what the ticket data shows before any AI",
        "",
        f"Source: {total:,} synthetic support tickets (see README for the dataset and licence).",
        "",
        NOT_IN_DATA,
    ]
    for path in sorted(SQL_DIR.glob("*.sql")):
        headers, rows = run_query(con, path.read_text(encoding="utf-8"))
        parts += ["", f"## {title_of(path)}", "", f"Query: `sql/{path.name}`", "", to_markdown(headers, rows)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
