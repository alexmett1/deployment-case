# Onboarding checklist

For a new support team adopting the classifier. Each item has an owner and a way to confirm it is done.

## Access and setup

- API key created in the team's own account, with a monthly spend limit set. Owner: admin. Check: limit visible in the billing page.
- Key stored in the secrets manager, not in code or chat. Owner: implementation. Check: `.env` is git-ignored.
- Model name and price recorded in `assumptions.json` with the date. Owner: implementation.
- Ticket export or webhook gives subject and body. Owner: helpdesk admin. Check: 10 sample tickets load.

## Fit to this team

- Map the team's queues to the category list, or edit the list and the guide together. Owner: support lead.
- Agree what "high" means here, in one sentence per queue. Owner: support lead.
- Two agents label 100 recent tickets. Owner: senior agents. Check: `labels/test_labels.csv` has 100 rows.
- Baseline numbers captured from the team's own data. Owner: implementation. Check: `results/baseline.md` updated.

## Before shadow mode

- `python -m unittest` passes. Owner: implementation.
- Evaluation run on the team's labels; threshold chosen and written down. Owner: implementation.
- Support lead has read the failure runbook and knows the kill switch. Owner: support lead.
- Weekly 30-minute review on the calendar for the first 6 weeks. Owner: support lead.

## Agent briefing (15 minutes)

- What the system does: suggests a queue and urgency. What it does not do: reply to customers.
- How to override a suggestion and why the reason matters.
- Where to report a wrong route: one shared channel, with the ticket link.
