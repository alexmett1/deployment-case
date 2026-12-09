"""Draws a fixed 100-ticket English test set and writes the blank labelling sheet.

Usage: python make_test_set.py   (run load_data.py first)

data/test_set.csv            ticket text plus the dataset's own labels (for comparison only)
labels/test_labels_template.csv  the same tickets without the dataset's labels, for blind hand-labelling
"""

from __future__ import annotations

import csv
import random

from common import DB_PATH, LABEL_TEMPLATE, TEST_SET, connect

SEED = 20261208
SIZE = 100
MAX_BODY_CHARS = 4000  # guard for other datasets; the longest ticket here is 1,147 characters


def draw(ids: list[int], size: int = SIZE, seed: int = SEED) -> list[int]:
    """Same ids in, same sample out."""
    return sorted(random.Random(seed).sample(sorted(ids), size))


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit("data/tickets.db not found. Run: python load_data.py")
    con = connect()
    ids = [
        r[0]
        for r in con.execute(
            "SELECT id FROM tickets WHERE language = 'en' AND LENGTH(body) <= ?", (MAX_BODY_CHARS,)
        )
    ]
    chosen = draw(ids)
    rows = [
        con.execute(
            "SELECT id, subject, body, queue, priority FROM tickets WHERE id = ?", (i,)
        ).fetchone()
        for i in chosen
    ]

    TEST_SET.parent.mkdir(parents=True, exist_ok=True)
    with TEST_SET.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "subject", "body", "dataset_queue", "dataset_priority"])
        for r in rows:
            w.writerow([r["id"], r["subject"], r["body"], r["queue"], r["priority"]])

    LABEL_TEMPLATE.parent.mkdir(parents=True, exist_ok=True)
    with LABEL_TEMPLATE.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "subject", "body", "human_category", "human_urgency", "notes"])
        for r in rows:
            w.writerow([r["id"], r["subject"], r["body"], "", "", ""])

    print(f"Wrote {len(rows)} tickets to {TEST_SET.name} and {LABEL_TEMPLATE.name} (seed {SEED}).")


if __name__ == "__main__":
    main()
