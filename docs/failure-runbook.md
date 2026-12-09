# Failure runbook

What to do when the classifier misbehaves. The safe default is always the same: send tickets to manual triage.

## Kill switch

Set the confidence threshold to 1.01. No ticket can reach it, so every ticket goes to people. Nothing else changes.

## Failures

| Symptom | Likely cause | First action | Fix |
|---|---|---|---|
| API errors or timeouts | Provider outage, bad key, spend limit hit | Confirm the kill switch is not needed: failed calls already go to manual triage | Check the provider status page and the spend limit; rotate the key if it leaked |
| Unreadable answers rise | Model changed or prompt edited | Pin the model version; roll back the prompt | Re-run `evaluate.py` before any prompt change goes live |
| Overrides jump in one queue | New product, policy or ticket type | Raise that queue's threshold or exclude it | Add the new case to the guide and the prompt; re-label and re-evaluate |
| High-urgency ticket routed as low | Ambiguous wording, or the model reads tone | Re-route it by hand and tell the customer-facing owner | Add the ticket to the test set; consider always reviewing tickets with outage or security words |
| Cost per 1,000 tickets climbs | Longer tickets, retries, or a price change | Compare mean input tokens with the evaluation | Trim quoted email history before the call; update prices in `assumptions.json` |
| A ticket tries to instruct the model | Prompt injection in the ticket text | No customer impact: the output is only a 2-character route | Keep the ticket fenced as data; add it to the test set |

## Weekly review (30 minutes)

1. Read every high-urgency ticket that was routed as medium or low.
2. Read 10 random auto-routed tickets.
3. Check override rate, error rate and cost against `docs/success-metrics.md`.
4. Decide: keep the threshold, raise it, or pause a queue. Write the decision down.

## Change rules

- Any prompt, model or threshold change is re-run against the labelled test set first.
- Record the prompt version in every prediction. `classify.py` does this already.
