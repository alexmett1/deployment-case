# Labelling guide

One page. Read it once before you start, and keep it open while you label.

## What you are making

A trusted answer key for 100 tickets. The classifier is scored against it, so the key matters more than the model.

## Steps

1. Copy `labels/test_labels_template.csv` to `labels/test_labels.csv`.
2. For each row, read the subject and body. Fill `human_category` and `human_urgency`.
3. Use the exact spellings below. `evaluate.py` rejects anything else.
4. If a ticket is unclear, pick your best answer and write why in `notes`.
5. Label blind. The template leaves out the dataset's labels, and the model has not run yet.

## Category: what the ticket needs, not which words it uses

| Category | Use when |
|---|---|
| Technical Support | The product is failing: errors, bugs, crashes, broken integrations |
| Product Support | How to use, set up or configure a product; features and compatibility |
| Customer Service | Account, order status, complaints and service issues not about billing or returns |
| IT Support | Internal IT: employee devices, network, access, passwords, internal systems |
| Billing and Payments | Invoices, charges, payment methods, subscriptions, billing refunds |
| Returns and Exchanges | Returning or exchanging a physical product, return shipping |
| Service Outages and Maintenance | A service is down or degraded for many users; planned maintenance |
| Sales and Pre-Sales | Pricing, quotes, demos and buying questions before a purchase |
| Human Resources | Employment, payroll, benefits, leave, hiring |
| General Inquiry | Anything that fits none of the above |

Tie-breakers:

- Failing vs. how-to: if something worked and now does not, use Technical Support. If the person never got it working, use Product Support.
- One user down vs. many: use Service Outages only when the ticket says or implies many users are affected.
- Refund of a charge is Billing. Refund after sending a product back is Returns.

## Urgency: the cost of waiting a day

| Urgency | Use when |
|---|---|
| high | Service down, data or security at risk, money lost, or a deadline within a day |
| medium | Something is broken but there is a workaround, or a time-sensitive question |
| low | Questions, requests and feedback with no current impact |

Judge the situation, not the tone. An angry ticket about a typo is low. A calm ticket about a data leak is high.

## After labelling

Run `python evaluate.py`. Then spot-check 10 rows where you and the model disagree. If your label was wrong, fix it and note the change.
