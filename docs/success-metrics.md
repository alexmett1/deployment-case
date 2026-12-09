# Success metrics

Targets below are proposals to agree with the support lead. They are not measurements.

## Primary

| Metric | How it is measured | Proposed target |
|---|---|---|
| Auto-route accuracy | Share of above-threshold tickets where category and urgency both match the agent's final answer | 95% or higher |
| Auto-route share | Share of all tickets routed without review | Set from the test-set evaluation, then tracked weekly |
| Triage minutes saved | (Tickets auto-routed) x (manual triage minutes) minus review minutes, per week | Above the upkeep hours in `assumptions.json` |

## Guardrail metrics

These must not get worse. If one does, pause and check the runbook.

| Metric | Why it matters |
|---|---|
| High-urgency tickets labelled low | The costly miss. Track every case by hand in the weekly review. |
| Time to first response on high-urgency tickets | Routing should make this faster, never slower. |
| Agent override rate by queue | A rise means the prompt or the queue definitions drifted. |
| API errors and timeouts | Each one sends a ticket to manual triage. Above 1% a day, investigate. |
| Model cost per 1,000 tickets | Should match the evaluation figure within 20%. |

## What this dataset can and cannot show

The public dataset has no timestamps or handling times. So the case measures accuracy, confidence and model cost directly. Time saved and money saved rest on the labelled assumptions until a real team supplies its own numbers.
