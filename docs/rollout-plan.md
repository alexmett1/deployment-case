# Rollout plan

A plan for putting the triage classifier in front of a real support team. Nothing here has been run with a real team yet.

## Phase 0: before go-live (week 1)

- Pull 2 weeks of the team's own tickets. Re-run `sql/` on them to get real volume by queue and urgency.
- Have two agents label the same 100 tickets with `docs/labeling-guide.md`. Measure how often they agree.
- Agreement between people is the ceiling. Do not promise the model will beat it.
- Fill `assumptions.json` with the team's real hourly cost and triage time. Re-run `economics.py`.

## Phase 1: shadow mode (weeks 2 to 3)

- The classifier labels every new ticket, but people still route by hand. Its answer is logged, not shown.
- Compare its answers with the agents' each day. Recompute the confidence threshold on this live sample.
- Exit when auto-route accuracy meets the target on at least 300 shadow tickets.

## Phase 2: suggest mode (weeks 4 to 5)

- Agents see the suggested queue and urgency and accept or change it with one click.
- Track the override rate by queue. A high rate in one queue points to a prompt or label problem there.
- Exit when overrides on above-threshold tickets stay under the target for 2 weeks.

## Phase 3: auto-route above the threshold (week 6 on)

- Tickets at or above the threshold route on their own. Everything else goes to the triage queue as today.
- Start with the two largest queues only. Add others one at a time.
- Keep the kill switch in the runbook within reach of the support lead.

## Owners

| Role | Owns |
|---|---|
| Support lead | Go and no-go at each phase, the kill switch, weekly review |
| Implementation owner | Prompt, threshold, monitoring, this plan |
| Two senior agents | Labels, override reasons, weekly spot-check |

## Not in scope

Drafting replies, closing tickets, or any customer-facing message. This system only routes.
