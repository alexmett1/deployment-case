# Support-ticket triage case

An independent project. It tests whether one model call per ticket can route support tickets well enough to skip a person on some of them, and what that costs.

Read the one-page summary first: [docs/write-up.md](docs/write-up.md).

**Status:** the data load, baseline SQL, classifier, evaluation, cost model, tests and rollout documents are built. The hand labels and the API run are not done yet, so there are no accuracy or cost results yet.

## Run it in under 5 minutes

Needs Python 3.10 or newer. Steps 1 to 4 make no API calls and cost nothing.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python load_data.py        # 1. downloads about 26 MB, loads SQLite
python run_baseline.py     # 2. writes results/baseline.md
python make_test_set.py    # 3. draws the fixed 100-ticket test set
python classify.py         # 4. prints the token estimate; no API call
python -m unittest         # 26 tests; no network, no API
```

Then, to score the classifier:

1. Label the test set: copy `labels/test_labels_template.csv` to `labels/test_labels.csv` and follow [docs/labeling-guide.md](docs/labeling-guide.md).
2. Copy `.env.example` to `.env`. Add your own API key and a model that returns logprobs.
3. Put the model's prices and the date you checked them in `assumptions.json`. Run `python classify.py` again to see the dollar estimate.
4. `python classify.py --run` calls the API once per ticket and writes `results/predictions.jsonl`.
5. `python evaluate.py` writes `results/evaluation.md`.
6. Fill the four cost assumptions in `assumptions.json`, then run `python economics.py`.

## Files

| Path | What it does |
|---|---|
| `load_data.py` | Downloads the CSV and loads it into `data/tickets.db` |
| `sql/` | Baseline queries: volume by queue and priority, queue by priority, language and type, ticket length |
| `run_baseline.py` | Runs every query and writes `results/baseline.md` |
| `make_test_set.py` | Draws 100 English tickets with a fixed seed; writes the blank labelling sheet |
| `classify.py` | One API call per ticket; reply is a queue digit and an urgency letter; confidence from logprobs |
| `evaluate.py` | Accuracy, confusion matrices, threshold sweep, latency, cost per 1,000 tickets |
| `economics.py` | Manual vs. classifier cost per 1,000 tickets, and break-even volume |
| `assumptions.json` | Every number that is not measured, each labelled as an assumption |
| `docs/` | Labelling guide, rollout plan, onboarding checklist, success metrics, failure runbook, write-up |
| `tests/` | Unit tests for parsing, scoring, thresholds, cost math and the SQL |

## Design choices

- **Standard library plus the `openai` package.** No web framework and no data libraries, so it runs anywhere Python does.
- **Two-character answers.** Short replies are cheap, easy to check and give a clean confidence score.
- **Estimate first.** `classify.py` does nothing paid unless you pass `--run`.
- **Blind labels.** The labelling sheet leaves out the dataset's own labels. `evaluate.py --against dataset` compares with them separately, as a sanity check.
- **Unknowns stay unknown.** Empty assumptions stop `economics.py` with a message rather than falling back to a default.

## Data and licence

Tickets: [Tobi-Bueck/customer-support-tickets](https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets), file `aa_dataset-tickets-multi-lang-5-2-50-version.csv`, CC BY-NC 4.0. The tickets are synthetic. This project is non-commercial. `data/test_set.csv` and the labelling template hold 100 tickets from that dataset under the same licence. The raw file and the database are not committed.

Note: the dataset page lists more rows for its default configuration than this CSV holds (28,587). This project uses only this file.
