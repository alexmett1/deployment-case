"""Downloads the ticket dataset (if needed) and loads it into SQLite.

Usage: python load_data.py
"""

from __future__ import annotations

import csv
import sys
import urllib.request

from common import DATASET_URL, DB_PATH, RAW_CSV, connect

SCHEMA = """
DROP TABLE IF EXISTS tickets;
CREATE TABLE tickets (
    id INTEGER PRIMARY KEY,
    subject TEXT,
    body TEXT NOT NULL,
    answer TEXT,
    type TEXT,
    queue TEXT NOT NULL,
    priority TEXT NOT NULL,
    language TEXT NOT NULL,
    version TEXT,
    tags TEXT
);
CREATE INDEX idx_tickets_language ON tickets(language);
CREATE INDEX idx_tickets_queue ON tickets(queue);
"""


def download() -> None:
    RAW_CSV.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading the dataset (about 26 MB) to {RAW_CSV.relative_to(RAW_CSV.parents[2])} ...")
    urllib.request.urlretrieve(DATASET_URL, RAW_CSV)


def main() -> None:
    if not RAW_CSV.exists():
        download()
    csv.field_size_limit(sys.maxsize)
    with RAW_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = connect()
    con.executescript(SCHEMA)
    con.executemany(
        "INSERT INTO tickets (id, subject, body, answer, type, queue, priority, language, version, tags) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (
                i,
                r["subject"],
                r["body"],
                r["answer"],
                r["type"],
                r["queue"],
                r["priority"],
                r["language"],
                r["version"],
                ",".join(r[f"tag_{n}"] for n in range(1, 9) if r.get(f"tag_{n}")),
            )
            for i, r in enumerate(rows, start=1)
        ],
    )
    con.commit()
    count = con.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    print(f"Loaded {count:,} tickets into {DB_PATH.name}.")


if __name__ == "__main__":
    main()
