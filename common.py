"""Shared paths, label sets and helpers. Standard library only."""

from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_CSV = ROOT / "data" / "raw" / "tickets.csv"
DB_PATH = ROOT / "data" / "tickets.db"
TEST_SET = ROOT / "data" / "test_set.csv"
LABEL_TEMPLATE = ROOT / "labels" / "test_labels_template.csv"
LABELS = ROOT / "labels" / "test_labels.csv"
PREDICTIONS = ROOT / "results" / "predictions.jsonl"
EVALUATION_JSON = ROOT / "results" / "evaluation.json"
ASSUMPTIONS = ROOT / "assumptions.json"

DATASET_URL = (
    "https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets/resolve/main/"
    "aa_dataset-tickets-multi-lang-5-2-50-version.csv"
)

# The dataset's ten queues, in a fixed order. The model answers with the digit.
CATEGORIES = [
    "Technical Support",
    "Product Support",
    "Customer Service",
    "IT Support",
    "Billing and Payments",
    "Returns and Exchanges",
    "Service Outages and Maintenance",
    "Sales and Pre-Sales",
    "Human Resources",
    "General Inquiry",
]
URGENCIES = {"L": "low", "M": "medium", "H": "high"}


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def load_env(path: Path = ROOT / ".env") -> None:
    """Minimal .env reader: KEY=value lines; existing environment variables win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def load_assumptions() -> dict:
    """Reads assumptions.json. Values left as null have not been supplied yet."""
    data = json.loads(ASSUMPTIONS.read_text(encoding="utf-8"))
    return {k: v["value"] if isinstance(v, dict) and "value" in v else v for k, v in data.items()}


def require(assumptions: dict, *keys: str) -> None:
    missing = [k for k in keys if assumptions.get(k) is None]
    if missing:
        raise SystemExit(
            "Missing assumptions in assumptions.json: "
            + ", ".join(missing)
            + ". Fill them in (each is labelled as an assumption in the results) and re-run."
        )
