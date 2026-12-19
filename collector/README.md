# Collector

This package collects raw monitoring items for the Data Contracts project.

## Install

Use Python 3.11 or newer, then install the project dependencies:

```bash
pip install -r requirements.txt
```

## Run

Run every available collector, using the last 7 days by default:

```bash
python -m collector.run
```

Choose one source + a UTC start date + an output directory when needed:

```bash
python -m collector.run --source rss --since 2026-01-01 --out data/raw
```

`--source` accepts `all`, `github_releases`, `rss`, `hackernews`, or `arxiv`. `--since` uses `YYYY-MM-DD`; `--out` defaults to `data/raw`. Results are saved as UTF-8 JSON Lines files named `<timestamp>_<source_type>.jsonl`.

## Sources

- `github_releases`: Public GitHub Atom feeds. The collector reads `<repo>/releases.atom`, falling back to `<repo>/tags.atom` if the releases feed is empty. Each feed provides roughly its 10 most recent entries.
- `rss`: Configured RSS or Atom blog/news feeds.
- `hackernews`: The public Algolia Hacker News search API.
- `arxiv`: The public arXiv Atom API.

## Add a source ?

Edit `config/sources.yaml`; collection code does not need changing for another configured repository, feed, or search term. Add GitHub repositories under `github_releases.repositories`, feeds under `rss.feeds` (`name`, `url`, and optional `tool`), and query strings under `hackernews.search_terms` or `arxiv.search_terms`.

## Output format

Each JSONL line is one raw item with these fields:

- `id`: Stable hash of source type and URL.
- `source_type`: `github_release`, `rss`, `hackernews`, `arxiv`, `reddit`, or `web`.
- `source_name`: Name of the originating repository or source.
- `tool`: One of the monitored tools when configured, otherwise `null`.
- `title`: Source-supplied item title.
- `url`: Original item URL.
- `published_at`: Source publication timestamp in ISO 8601 UTC, or `null`.
- `collected_at`: Collection timestamp in ISO 8601 UTC.
- `author`: Source-supplied author, or `null`.
- `text`: Raw source content, summary, abstract, or release notes.
- `extra`: Source-specific metadata such as a feed URL, HN statistics, or arXiv categories.

See `data/sample/` for small real-output examples. Those samples are raw input for the next pipeline stages.
