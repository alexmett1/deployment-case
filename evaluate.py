"""Scores classifier predictions against hand labels.

Usage:
  python evaluate.py                    against labels/test_labels.csv (Alex's hand labels)
  python evaluate.py --against dataset  against the dataset's own labels (a sanity check only)

Writes results/evaluation.json and results/evaluation.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from statistics import median

from common import (
    CATEGORIES,
    EVALUATION_JSON,
    LABELS,
    PREDICTIONS,
    ROOT,
    TEST_SET,
    URGENCIES,
    load_assumptions,
)

THRESHOLDS = [0.50, 0.60, 0.70, 0.80, 0.85, 0.90, 0.95, 0.97, 0.99]
URGENCY_VALUES = list(URGENCIES.values())


def load_labels(source: str) -> dict[int, tuple[str, str]]:
    if source == "dataset":
        path, cat_col, urg_col = TEST_SET, "dataset_queue", "dataset_priority"
    else:
        path, cat_col, urg_col = LABELS, "human_category", "human_urgency"
    if not path.exists():
        raise SystemExit(
            f"{path.relative_to(ROOT)} not found. Copy labels/test_labels_template.csv to "
            "labels/test_labels.csv and fill it in using docs/labeling-guide.md."
        )
    labels: dict[int, tuple[str, str]] = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cat, urg = row[cat_col].strip(), row[urg_col].strip().lower()
            if not cat and not urg:
                continue  # not labelled yet
            if cat not in CATEGORIES or urg not in URGENCY_VALUES:
                raise SystemExit(f"Row id={row['id']}: label {cat!r}/{urg!r} is not in the allowed lists.")
            labels[int(row["id"])] = (cat, urg)
    return labels


def load_predictions() -> dict[int, dict]:
    if not PREDICTIONS.exists():
        raise SystemExit("results/predictions.jsonl not found. Run: python classify.py --run")
    with PREDICTIONS.open(encoding="utf-8") as f:
        return {rec["id"]: rec for rec in map(json.loads, f) if rec}


def accuracy(pairs: list[tuple[object, object]]) -> float | None:
    return sum(t == p for t, p in pairs) / len(pairs) if pairs else None


def confusion(pairs: list[tuple[str, str | None]], labels: list[str]) -> dict[str, dict[str, int]]:
    """matrix[true][predicted]; a missing prediction counts as 'none'."""
    cols = labels + ["none"]
    matrix = {t: {p: 0 for p in cols} for t in labels}
    for t, p in pairs:
        matrix[t][p if p in labels else "none"] += 1
    return matrix


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float] | None:
    """95% interval for a proportion; honest about small samples."""
    if n == 0:
        return None
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def threshold_sweep(items: list[tuple[float, bool]], thresholds: list[float] = THRESHOLDS) -> list[dict]:
    """items: (confidence, both labels correct). Tickets at or above the threshold route without review."""
    rows = []
    for th in thresholds:
        auto = [ok for conf, ok in items if conf >= th]
        rows.append(
            {
                "threshold": th,
                "auto_count": len(auto),
                "coverage": len(auto) / len(items) if items else 0.0,
                "auto_accuracy": sum(auto) / len(auto) if auto else None,
            }
        )
    return rows


def pick_threshold(sweep: list[dict], target: float) -> dict | None:
    """Lowest threshold (most automation) whose auto-routed accuracy meets the target."""
    ok = [r for r in sweep if r["auto_accuracy"] is not None and r["auto_accuracy"] >= target]
    return min(ok, key=lambda r: r["threshold"]) if ok else None


def cost_per_1000(preds: list[dict], price_in: float | None, price_out: float | None) -> dict:
    scored = [p for p in preds if "input_tokens" in p]
    if not scored:
        return {"mean_input_tokens": None, "mean_output_tokens": None, "cost_per_1000_usd": None}
    mean_in = sum(p["input_tokens"] for p in scored) / len(scored)
    mean_out = sum(p["output_tokens"] for p in scored) / len(scored)
    cost = None
    if price_in is not None and price_out is not None:
        cost = 1000 * (mean_in * price_in + mean_out * price_out) / 1e6
    return {"mean_input_tokens": mean_in, "mean_output_tokens": mean_out, "cost_per_1000_usd": cost}


def evaluate(labels: dict[int, tuple[str, str]], preds: dict[int, dict], assumptions: dict) -> dict:
    ids = sorted(set(labels) & set(preds))
    if not ids:
        raise SystemExit("No ticket has both a label and a prediction.")
    cat_pairs = [(labels[i][0], preds[i].get("category")) for i in ids]
    urg_pairs = [(labels[i][1], preds[i].get("urgency")) for i in ids]
    both = [(labels[i], (preds[i].get("category"), preds[i].get("urgency"))) for i in ids]
    items = [(preds[i].get("confidence") or 0.0, labels[i] == (preds[i].get("category"), preds[i].get("urgency"))) for i in ids]
    target = assumptions.get("target_auto_route_accuracy")
    sweep = threshold_sweep(items)
    chosen = pick_threshold(sweep, target) if target is not None else None
    latencies = sorted(preds[i]["latency_ms"] for i in ids if "latency_ms" in preds[i])
    result = {
        "n": len(ids),
        "model": preds[ids[0]].get("model"),
        "prompt_version": preds[ids[0]].get("prompt_version"),
        "errors": sum(1 for i in ids if preds[i].get("error")),
        "unparsed": sum(1 for i in ids if preds[i].get("category") is None),
        "category_accuracy": accuracy(cat_pairs),
        "urgency_accuracy": accuracy(urg_pairs),
        "both_accuracy": accuracy(both),
        "category_confusion": confusion(cat_pairs, CATEGORIES),
        "urgency_confusion": confusion(urg_pairs, URGENCY_VALUES),
        "target_auto_route_accuracy": target,
        "threshold_sweep": sweep,
        "chosen": chosen,
        "latency_ms_median": median(latencies) if latencies else None,
        "latency_ms_p95": latencies[max(0, math.ceil(0.95 * len(latencies)) - 1)] if latencies else None,
    }
    if chosen:
        ok = round(chosen["auto_accuracy"] * chosen["auto_count"])
        result["chosen_auto_accuracy_95ci"] = wilson_interval(ok, chosen["auto_count"])
    result.update(
        cost_per_1000(
            [preds[i] for i in ids],
            assumptions.get("price_per_million_input_tokens_usd"),
            assumptions.get("price_per_million_output_tokens_usd"),
        )
    )
    return result


def pct(v: float | None) -> str:
    return "n/a" if v is None else f"{100 * v:.1f}%"


def to_markdown(r: dict, source: str) -> str:
    lines = [
        "# Classifier evaluation",
        "",
        f"Labels: {'hand labels (labels/test_labels.csv)' if source == 'human' else 'dataset labels (sanity check only)'}",
        f"Model: {r['model']} · prompt {r['prompt_version']} · tickets scored: {r['n']}",
        f"API errors: {r['errors']} · unreadable answers: {r['unparsed']}",
        "",
        f"- Category accuracy: {pct(r['category_accuracy'])}",
        f"- Urgency accuracy: {pct(r['urgency_accuracy'])}",
        f"- Both right: {pct(r['both_accuracy'])}",
        f"- Median latency: {r['latency_ms_median']} ms · p95: {r['latency_ms_p95']} ms",
    ]
    cost = r["cost_per_1000_usd"]
    lines.append(
        f"- Model cost per 1,000 tickets: {'prices not set in assumptions.json' if cost is None else f'${cost:.4f}'}"
    )
    lines += ["", "## Confidence threshold", "", "| threshold | auto-routed | share | accuracy when auto-routed |", "|---|---|---|---|"]
    for s in r["threshold_sweep"]:
        lines.append(f"| {s['threshold']:.2f} | {s['auto_count']} | {pct(s['coverage'])} | {pct(s['auto_accuracy'])} |")
    c = r["chosen"]
    lines.append("")
    if c:
        lo, hi = r["chosen_auto_accuracy_95ci"]
        lines.append(
            f"Chosen threshold: {c['threshold']:.2f}. It is the lowest that meets the proposed "
            f"{pct(r['target_auto_route_accuracy'])} target. {pct(c['coverage'])} of tickets route "
            f"without review; the rest go to a person. With {c['auto_count']} tickets, the 95% interval "
            f"on that accuracy is {pct(lo)} to {pct(hi)}."
        )
    else:
        lines.append("No threshold meets the target on this test set, so every ticket goes to review.")
    lines += ["", "## Category confusion (rows: label, columns: prediction)", ""]
    short = [n.split()[0] for n in CATEGORIES] + ["none"]
    lines += ["| label | " + " | ".join(short) + " |", "|" + "---|" * (len(short) + 1)]
    for t, row in r["category_confusion"].items():
        lines.append(f"| {t} | " + " | ".join(str(v) for v in row.values()) + " |")
    lines += ["", "## Urgency confusion", "", "| label | " + " | ".join(URGENCY_VALUES + ["none"]) + " |", "|---|---|---|---|---|"]
    for t, row in r["urgency_confusion"].items():
        lines.append(f"| {t} | " + " | ".join(str(v) for v in row.values()) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--against", choices=["human", "dataset"], default="human")
    args = parser.parse_args()

    result = evaluate(load_labels(args.against), load_predictions(), load_assumptions())
    result["label_source"] = args.against
    suffix = "" if args.against == "human" else "_dataset_labels"
    json_path = EVALUATION_JSON.with_name(f"evaluation{suffix}.json")
    md_path = EVALUATION_JSON.with_name(f"evaluation{suffix}.md")
    json_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(to_markdown(result, args.against), encoding="utf-8")
    print(md_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
