# Baseline: what the ticket data shows before any AI

Source: 28,587 synthetic support tickets (see README for the dataset and licence).

This dataset has no timestamps, handling times, agent IDs or reassignment history. So handling time, backlog age and misroute rate cannot be measured from it. The cost model uses Alex's labelled assumptions for handling time instead.

## Ticket volume by queue (the dataset's category label), largest first.

Query: `sql/01_volume_by_queue.sql`

| queue | tickets | pct |
|---|---|---|
| Technical Support | 8,362 | 29.3 |
| Product Support | 5,252 | 18.4 |
| Customer Service | 4,268 | 14.9 |
| IT Support | 3,433 | 12.0 |
| Billing and Payments | 2,788 | 9.8 |
| Returns and Exchanges | 1,437 | 5.0 |
| Service Outages and Maintenance | 1,148 | 4.0 |
| Sales and Pre-Sales | 918 | 3.2 |
| Human Resources | 576 | 2.0 |
| General Inquiry | 405 | 1.4 |

## Ticket volume by priority (the dataset's urgency label).

Query: `sql/02_volume_by_priority.sql`

| priority | tickets | pct |
|---|---|---|
| high | 11,178 | 39.1 |
| medium | 11,515 | 40.3 |
| low | 5,894 | 20.6 |

## Queue by priority: where the high-priority work lands.

Query: `sql/03_queue_by_priority.sql`

| queue | high | medium | low | high_pct |
|---|---|---|---|---|
| Technical Support | 4,900 | 2,536 | 926 | 58.6 |
| IT Support | 1,677 | 1,451 | 305 | 48.8 |
| Product Support | 1,554 | 2,640 | 1,058 | 29.6 |
| Billing and Payments | 852 | 1,334 | 602 | 30.6 |
| Service Outages and Maintenance | 815 | 201 | 132 | 71.0 |
| Customer Service | 805 | 1,966 | 1,497 | 18.9 |
| Returns and Exchanges | 307 | 599 | 531 | 21.4 |
| Sales and Pre-Sales | 161 | 425 | 332 | 17.5 |
| Human Resources | 55 | 235 | 286 | 9.5 |
| General Inquiry | 52 | 128 | 225 | 12.8 |

## Language and ticket-type mix. Only English tickets go into the test set.

Query: `sql/04_language_and_type.sql`

| language | type | tickets |
|---|---|---|
| de | Incident | 4,895 |
| de | Request | 3,522 |
| de | Problem | 2,615 |
| de | Change | 1,217 |
| en | Incident | 6,571 |
| en | Request | 4,665 |
| en | Problem | 3,397 |
| en | Change | 1,705 |

## Body length in characters by language. Drives the token estimate for the classifier.

Query: `sql/05_body_length.sql`

| language | tickets | avg_chars | min_chars | max_chars |
|---|---|---|---|---|
| en | 16,338 | 368 | 6 | 1,147 |
| de | 12,249 | 413 | 7 | 1,469 |
