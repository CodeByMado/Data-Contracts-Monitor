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

## Categorize collected data

The categorization stage is responsible for sorting cleaned articles and news items into useful topics. This part is assigned to Lina.

Run the classifier after the cleaning stage:

```bash
python -m classifier.classify
```

The classifier reads `data/cleaned/cleaned_items.jsonl` and writes the categorized items to:

```text
data/classified/classified_items.jsonl
```

For each item, the classifier:

- adds a `category` field based on keywords in the title and text;
- detects the corresponding monitored tool in the `tool` field;
- gives extra weight to keywords found in the title;
- assigns a default category when no relevant topic is found.

The available categories are:

- `CI/CD`
- `Data Mesh`
- `Schema & Validation`
- `Data Quality`
- `Standards`
- `Nouvelles versions`
- `Newsletter`
- `Recherche`
- `Hors sujet`
- `Autre`

The six monitored tools are JSON Schema, Protobuf, OpenDataContract, Gable, Data Mesh Manager, and Schemathesis.


## Website

The website is a static page in `docs/` (HTML, CSS, JavaScript). It reads `docs/data/site_data.json`, which is exported from the SQLite database.

Full pipeline, in order:

```bash
python -m collector.run --source all --out data/raw
python -m cleaning.clean_data
python -m classifier.classify
python -m warehouse.ingest
python -m alerts.runner
python -m web.export_site_data
```

Open the site locally (a small local server is needed so the browser can read the JSON file):

```bash
cd docs
python -m http.server 8000
```

Then visit http://localhost:8000.

To put the site online: GitHub repository > Settings > Pages > Deploy from a branch > `main` / `/docs`.