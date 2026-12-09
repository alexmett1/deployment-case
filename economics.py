"""Unit economics: manual triage vs. classifier plus human review.

Usage:
  python economics.py                   uses results/evaluation.json and assumptions.json
  python economics.py --coverage 0.6    try a different auto-route share

Writes results/economics.md. Every input that is an assumption is labelled as one.
"""

from __future__ import annotations

import argparse
import json
import math

from common import EVALUATION_JSON, ROOT, load_assumptions, require

OUT = ROOT / "results" / "economics.md"
NEEDED = (
    "hourly_cost_usd",
    "triage_minutes_per_ticket",
    "review_minutes_per_flagged_ticket",
    "maintenance_hours_per_month",
)


def compute(a: dict, coverage: float, model_cost_per_1000: float) -> dict:
    """coverage: share of tickets routed without review (0 to 1)."""
    if not 0 <= coverage <= 1:
        raise ValueError("coverage must be between 0 and 1")
    hourly = a["hourly_cost_usd"]
    manual = 1000 * a["triage_minutes_per_ticket"] / 60 * hourly
    review = (1 - coverage) * 1000 * a["review_minutes_per_flagged_ticket"] / 60 * hourly
    ai = model_cost_per_1000 + review
    saving_per_ticket = (manual - ai) / 1000
    fixed_monthly = a["maintenance_hours_per_month"] * hourly
    break_even = math.ceil(fixed_monthly / saving_per_ticket) if saving_per_ticket > 0 else None
    return {
        "manual_cost_per_1000": manual,
        "model_cost_per_1000": model_cost_per_1000,
        "review_cost_per_1000": review,
        "ai_cost_per_1000": ai,
        "saving_per_1000": manual - ai,
        "fixed_monthly_cost": fixed_monthly,
        "break_even_tickets_per_month": break_even,
    }


def to_markdown(a: dict, coverage: float, r: dict, coverage_source: str) -> str:
    be = r["break_even_tickets_per_month"]
    return "\n".join(
        [
            "# Unit economics",
            "",
            "## Inputs",
            "",
            f"- Agent cost: ${a['hourly_cost_usd']:.2f}/hour (assumption)",
            f"- Manual triage: {a['triage_minutes_per_ticket']} min/ticket (assumption)",
            f"- Review of a flagged ticket: {a['review_minutes_per_flagged_ticket']} min (assumption)",
            f"- Upkeep: {a['maintenance_hours_per_month']} hours/month (assumption)",
            f"- Auto-routed share: {100 * coverage:.1f}% ({coverage_source})",
            f"- Model prices checked on: {a.get('price_checked_on')}",
            "",
            "## Cost per 1,000 tickets",
            "",
            "| | USD |",
            "|---|---|",
            f"| Manual triage | {r['manual_cost_per_1000']:,.2f} |",
            f"| Model calls | {r['model_cost_per_1000']:,.4f} |",
            f"| Human review of flagged tickets | {r['review_cost_per_1000']:,.2f} |",
            f"| Classifier total | {r['ai_cost_per_1000']:,.2f} |",
            f"| Saving | {r['saving_per_1000']:,.2f} |",
            "",
            "## Break-even",
            "",
            f"Upkeep costs ${r['fixed_monthly_cost']:,.2f} a month.",
            (
                f"The classifier pays for itself above {be:,} tickets a month."
                if be is not None
                else "At these inputs the classifier never saves money, so there is no break-even volume."
            ),
            "",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--coverage", type=float, help="override the auto-routed share (0 to 1)")
    parser.add_argument("--model-cost-per-1000", type=float, help="override the model cost per 1,000 tickets")
    args = parser.parse_args()

    a = load_assumptions()
    require(a, *NEEDED)
    ev = json.loads(EVALUATION_JSON.read_text(encoding="utf-8")) if EVALUATION_JSON.exists() else {}

    if args.coverage is not None:
        coverage, source = args.coverage, "scenario, not measured"
    elif ev.get("chosen"):
        coverage, source = ev["chosen"]["coverage"], "measured on the hand-labelled test set"
    else:
        raise SystemExit("No measured auto-route share yet. Run evaluate.py, or pass --coverage as a scenario.")

    if args.model_cost_per_1000 is not None:
        model_cost = args.model_cost_per_1000
    elif ev.get("cost_per_1000_usd") is not None:
        model_cost = ev["cost_per_1000_usd"]
    else:
        raise SystemExit("No measured model cost yet. Run evaluate.py with prices set, or pass --model-cost-per-1000.")

    result = compute(a, coverage, model_cost)
    OUT.write_text(to_markdown(a, coverage, result, source), encoding="utf-8")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
