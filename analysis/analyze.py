
import json
from pathlib import Path
import json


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
    detect_trend,
    detect_category_trends,
    detect_tool_trends
)

from analysis.summaries import generate_summary


# Find the project directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Classified articles file
DATA_FILE = PROJECT_ROOT / "data" / "classified" / "classified_items.jsonl"


def load_articles(file_path):
    """Load articles from a JSONL file."""

    articles = []

    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                articles.append(json.loads(line))

    return articles


def save_analysis_results(results):
    """Save analysis results as a JSON file."""

    output_folder = PROJECT_ROOT / "data" / "analysis"

    # Create the folder if it doesn't exist
    output_folder.mkdir(parents=True, exist_ok=True)

    output_file = output_folder / "analysis_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nAnalysis results saved to:", output_file)


def analyze():
    """Run all Math3 analysis functions."""

    articles = load_articles(DATA_FILE)

    # Calculate statistics
    total = count_articles(articles)
    categories = count_by_category(articles)
    tools = count_by_tool(articles)
    sources = count_by_source(articles)

    daily = count_by_day(articles)
    weekly = count_by_week(articles)
    monthly = count_by_month(articles)

    trend = detect_trend(articles)
    category_trends = detect_category_trends(articles)
    tool_trends = detect_tool_trends(articles)
    #results 
    results = {
    "total_articles": total,
    "articles_by_category": categories,
    "articles_by_tool": tools,
    "articles_by_source": sources,
    "articles_by_day": daily,
    "articles_by_week": weekly,
    "articles_by_month": monthly,
    "activity_trend": trend,
    "category_trends": category_trends,
    "tool_trends": tool_trends,
    "summary": generate_summary(articles, categories, tools, sources)
}

    # Display results
    print("-" * 45)
    print("       DATA CONTRACTS MONITOR")
    print("          ANALYSIS")
    print("-" * 45)

    print("\nTOTAL ARTICLES:", total)

    print("\nARTICLES BY CATEGORY:")
    print(categories)

    print("\nARTICLES BY TOOL:")
    print(tools)

    print("\nARTICLES BY SOURCE:")
    print(sources)

    print("\nARTICLES BY DAY:")
    print(daily)

    print("\nARTICLES BY WEEK:")
    print(weekly)

    print("\nARTICLES BY MONTH:")
    print(monthly)
    print("-" * 15)
    print("\nACTIVITY TREND:")
    print(trend)
    print("\nCATEGORY TRENDS:")
    print(category_trends)

    print("\nTOOL TRENDS:")
    print(tool_trends)

    # Generate automatic summary
    print("\nAUTOMATIC SUMMARY:")
    print(generate_summary(articles, categories, tools, sources))

    save_analysis_results(results)
if __name__ == "__main__":
    analyze()
