
from collections import Counter, defaultdict
from datetime import datetime


def get_week(published_at):
    date = datetime.fromisoformat(
        published_at.replace("Z", "+00:00")
    ).date()

    year, week, _ = date.isocalendar()
    return f"{year}-W{week:02d}"


def count_by_day(items):
    dates = []

    for item in items:
        published_at = item.get("published_at")
        if not published_at:
            continue

        try:
            date = datetime.fromisoformat(
                published_at.replace("Z", "+00:00")
            ).date()
            dates.append(str(date))
        except ValueError:
            continue

    return dict(sorted(Counter(dates).items()))


def count_by_week(items):
    weeks = []

    for item in items:
        published_at = item.get("published_at")
        if not published_at:
            continue

        try:
            weeks.append(get_week(published_at))
        except ValueError:
            continue

    return dict(sorted(Counter(weeks).items()))


def count_by_month(items):
    months = []

    for item in items:
        published_at = item.get("published_at")
        if not published_at:
            continue

        try:
            date = datetime.fromisoformat(
                published_at.replace("Z", "+00:00")
            ).date()
            months.append(date.strftime("%Y-%m"))
        except ValueError:
            continue

    return dict(sorted(Counter(months).items()))


def detect_trend(items):
    daily_counts = count_by_day(items)

    if len(daily_counts) < 2:
        return {"trend": "Not enough data"}

    dates = list(daily_counts.keys())

    previous_day = daily_counts[dates[-2]]
    latest_day = daily_counts[dates[-1]]

    difference = latest_day - previous_day

    if difference > 0:
        trend = "Increasing"
    elif difference < 0:
        trend = "Decreasing"
    else:
        trend = "Stable"

    return {
        "trend": trend,
        "previous_day": previous_day,
        "latest_day": latest_day,
        "difference": difference
    }


def count_by_field_and_week(items, field):
    """Count articles by category or tool for each week."""

    results = defaultdict(Counter)

    for item in items:
        published_at = item.get("published_at")
        value = item.get(field)

        if not published_at or not value:
            continue

        try:
            week = get_week(published_at)
            results[week][value] += 1
        except ValueError:
            continue

    return {
        week: dict(counts)
        for week, counts in sorted(results.items())
    }


def detect_field_trends(items, field):
    """Compare category or tool activity in the latest two weeks."""

    weekly_data = count_by_field_and_week(items, field)
    weeks = list(weekly_data.keys())

    if len(weeks) < 2:
        return {"trend": "Not enough data"}

    previous_week = weeks[-2]
    latest_week = weeks[-1]

    all_values = set(weekly_data[previous_week])
    all_values.update(weekly_data[latest_week])

    results = {}

    for value in sorted(all_values):
        previous_count = weekly_data[previous_week].get(value, 0)
        latest_count = weekly_data[latest_week].get(value, 0)

        difference = latest_count - previous_count

        if difference > 0:
            trend = "Increasing"
        elif difference < 0:
            trend = "Decreasing"
        else:
            trend = "Stable"

        results[value] = {
            "trend": trend,
            "previous_week": previous_count,
            "latest_week": latest_count,
            "difference": difference
        }

    return {
        "previous_week": previous_week,
        "latest_week": latest_week,
        "results": results
    }


def detect_category_trends(items):
    """Detect trends in relevant categories only."""

    relevant_items = [
        item for item in items
        if item.get("category") != "Hors sujet"
    ]

    return detect_field_trends(relevant_items, "category")



def detect_tool_trends(items):
    """Detect trends for all known tools."""

    known_tools = [
        "Gable",
        "Schemathesis",
        "OpenDataContract",
        "JSON Schema",
        "Protobuf",
        "Data Mesh Manager"
    ]

    weekly_data = count_by_field_and_week(items, "tool")
    weeks = sorted(weekly_data.keys())

    if len(weeks) < 2:
        return {"trend": "Not enough data"}

    previous_week = weeks[-2]
    latest_week = weeks[-1]

    results = {}

    for tool in known_tools:
        previous_count = weekly_data[previous_week].get(tool, 0)
        latest_count = weekly_data[latest_week].get(tool, 0)

        difference = latest_count - previous_count

        if difference > 0:
            trend = "Increasing"
        elif difference < 0:
            trend = "Decreasing"
        else:
            trend = "Stable"

        results[tool] = {
            "trend": trend,
            "previous_week": previous_count,
            "latest_week": latest_count,
            "difference": difference
        }

    return {
        "previous_week": previous_week,
        "latest_week": latest_week,
        "results": results
    }
