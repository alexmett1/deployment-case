# Support-ticket triage: one-page write-up

**Status: built and tested; not yet run against the API.** Accuracy, threshold and cost figures appear here only after the 100 hand labels exist and the API run is done.

## The problem

A support team reads every new ticket to pick a queue and an urgency. This is repeat work, and mistakes slow the costly tickets. The question: can one model call per ticket do the routing well enough to skip a person on some of it?

## The data

28,587 synthetic support tickets, in English (16,338) and German (12,249). Each has a subject, a body, one of 10 queues and a priority. Source: the Tobi-Bueck/customer-support-tickets dataset on Hugging Face, licensed CC BY-NC 4.0.

What the baseline SQL shows (`results/baseline.md`):

- Technical Support and Product Support hold 47.7% of tickets. The smallest three queues together hold 6.6%.
- 39.1% of tickets are high priority. In Service Outages it is 71.0%; in Human Resources, 9.5%.
- The data has no timestamps or handling times. So time saved cannot be measured here. It rests on labelled assumptions.

## The approach

- One call per ticket, a fixed prompt and temperature 0. The model replies with two characters: a queue digit and an urgency letter.
- The probability of that reply, from token logprobs, is the confidence score.
- Tickets at or above a confidence threshold route on their own. The rest go to a person.
- The threshold is the lowest one where auto-routed tickets hit a proposed 95% accuracy on the hand-labelled test set.
- The ticket text is fenced as data. An instruction hidden in a ticket can at most change a 2-character route.

## How it is scored

- 100 English tickets drawn with a fixed seed. Alex labels them blind with `docs/labeling-guide.md`.
- Reported: category, urgency and both-right accuracy; confusion matrices; accuracy and share at each threshold, with a 95% interval; median and p95 latency.
- Cost per 1,000 tickets uses the token counts the API returns and the price list on the run date.

## The economics

Manual cost per 1,000 tickets is compared with model cost plus review time for flagged tickets. Break-even volume is monthly upkeep divided by the saving per ticket. Every input that is not measured is labelled as an assumption in `assumptions.json`.

## Known limits

- The tickets are synthetic. Real tickets are messier, and quoted email threads add tokens.
- The random 100 include no Human Resources or General Inquiry tickets, which hold 3.4% of the data. Their accuracy is untested.
- 100 labels from one person give wide intervals. A real rollout starts with two labellers and a shadow period (`docs/rollout-plan.md`).
- The test set is English only, though 43% of the data is German.

## Rollout documents

- `docs/rollout-plan.md`: shadow mode, then suggest mode, then auto-route.
- `docs/onboarding-checklist.md`
- `docs/success-metrics.md`
- `docs/failure-runbook.md`
