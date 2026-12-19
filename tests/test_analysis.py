
import json
from pathlib import Path

from analysis.metrics import (
    count_articles,
    count_by_category,
    count_by_tool,
    count_by_source
)

from analysis.trends import (
    count_by_day,
    count_by_week,
    count_by_month,
    detect_trend
)
from analysis.summaries import generate_summary

# Find the project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Location of the classified data
DATA_FILE = PROJECT_ROOT / "data" / "classified" / "classified_items.jsonl"


def load_articles(file_path):
    articles = []

    if not file_path.exists():
        return articles

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                articles.append(json.loads(line))

    return articles


def sample_articles():
    return [
        {
            "category": "CI/CD",
            "tool": "Gable",
            "source_type": "github_release",
            "published_at": "2026-12-18T10:00:00Z"
        },
        {
            "category": "Schema & Validation",
            "tool": "JSON Schema",
            "source_type": "rss",
            "published_at": "2026-12-19T10:00:00Z"
        },
        {
            "category": "CI/CD",
            "tool": "Gable",
            "source_type": "github_release",
            "published_at": "2026-12-19T12:00:00Z"
        }
    ]


def test_analysis_metrics():
    articles = sample_articles()

    assert count_articles(articles) == 3
    assert count_by_category(articles) == {
        "CI/CD": 2,
        "Schema & Validation": 1
    }
    assert count_by_tool(articles) == {
        "Gable": 2,
        "JSON Schema": 1
    }
    assert count_by_source(articles) == {
        "github_release": 2,
        "rss": 1
    }


def test_analysis_period_counts():
    articles = sample_articles()

    assert count_by_day(articles) == {
        "2026-12-18": 1,
        "2026-12-19": 2
    }
    assert count_by_week(articles) == {"2026-W51": 3}
    assert count_by_month(articles) == {"2026-12": 3}


def test_analysis_trend():
    articles = sample_articles()

    assert detect_trend(articles) == {
        "trend": "Increasing",
        "previous_day": 1,
        "latest_day": 2,
        "difference": 1
    }


def test_analysis_summary():
    articles = sample_articles()
    summary = generate_summary(
        articles,
        count_by_category(articles),
        count_by_tool(articles),
        count_by_source(articles)
    )

    assert "3 articles" in summary
    assert "CI/CD" in summary
    assert "Gable" in summary
    assert "github_release" in summary


def test_real_classified_data_analysis_when_available():
    articles = load_articles(DATA_FILE)

    if not articles:
        return

    assert count_articles(articles) > 0
    assert count_by_category(articles)
    assert count_by_source(articles)
