# Data-Contracts-Monitor

Automated monitoring (veille) tool that collects, filters, categorizes, and analyzes news, releases, and articles about data contracts, then serves trends, tool comparisons, and alerts through a searchable web dashboard.

## Project pipeline

This project follows five stages:

1. Collect — download raw releases, articles, and discussions.
2. Filter — remove duplicates and irrelevant items.
3. Categorize — assign topics and monitored tools.
4. Analyze — produce counts, trends, and summaries.
5. Deliver — show results in the dashboard and alerts.

## Current collection module

The collection stage gathers raw data from:

- GitHub release/tag Atom feeds
- RSS/Atom feeds
- Hacker News via the Algolia API
- arXiv via its public API

Collection documentation and commands: [collector/README.md](collector/README.md)

## Run the collector

```bash
pip install -r requirements.txt
python -m collector.run --source all --out data/raw
```

Raw JSONL files are written to `data/raw/`.

## Clean collected data

After collection, run the cleaning stage:

```bash
python -m cleaning.clean_data
```

The cleaner reads every JSONL file in `data/raw/`, removes duplicate or unusable records, removes HTML from titles and text, and writes the result to:

```text
data/cleaned/cleaned_items.jsonl
```

To run all project tests, including collection and cleaning tests:

```bash
python -m pytest -q
```
