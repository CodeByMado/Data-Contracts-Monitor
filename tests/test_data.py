
from analysis.metrics import (
    count_articles,
    count_by_category,
    count_by_tool,
    count_by_source
)

# Small example dataset

articles = [
    {
        "category": "CI/CD",
        "tool": "Gable",
        "source_type": "github_release",
        "published_at": "2026-12-09T22:38:07Z"
    },
    {
        "category": "Schema & Validation",
        "tool": "JSON Schema",
        "source_type": "rss",
        "published_at": "2026-12-09T14:30:00Z"
    },
    {
        "category": "CI/CD",
        "tool": "Gable",
        "source_type": "hackernews",
        "published_at": "2026-12-10T10:00:00Z"
    },
    {
        "category": "Recherche",
        "tool": None,
        "source_type": "arxiv",
        "published_at": "2026-12-11T15:00:00Z"
    }
]


print("Total articles:", count_articles(articles))

print("Articles by category:")
print(count_by_category(articles))

print("Articles by tool:")
print(count_by_tool(articles))

print("Articles by source:")
print(count_by_source(articles))

# Per day
from analysis.trends import count_by_day

print("\nArticles by day:")
print(count_by_day(articles))
# Per week - month 
from analysis.trends import count_by_week, count_by_month

print("\nArticles by week:")
print(count_by_week(articles))

print("\nArticles by month:")
print(count_by_month(articles))

# detect whether activity is increasing or decreasing.
from analysis.trends import detect_trend

print("\nActivity trend:")
print(detect_trend(articles))