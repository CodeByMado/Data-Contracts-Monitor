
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

# Find the project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Location of the classified data
DATA_FILE = PROJECT_ROOT / "data" / "classified" / "classified_items.jsonl"


def load_articles(file_path):
    articles = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                articles.append(json.loads(line))

    return articles


def main():
    articles = load_articles(DATA_FILE)

    print("TOTAL ARTICLES:", count_articles(articles))

    print("\nARTICLES BY CATEGORY:")
    print(count_by_category(articles))

    print("\nARTICLES BY TOOL:")
    print(count_by_tool(articles))

    print("\nARTICLES BY SOURCE:")
    print(count_by_source(articles))

    print("\nARTICLES BY DAY:")
    print(count_by_day(articles))

    print("\nARTICLES BY WEEK:")
    print(count_by_week(articles))

    print("\nARTICLES BY MONTH:")
    print(count_by_month(articles))

    print("\nACTIVITY TREND:")
    print(detect_trend(articles))


if __name__ == "__main__":
    main()
