
def generate_summary(items, category_counts, tool_counts, source_counts):
    """
    Generate a short summary of the collected articles.
    """

    total = len(items)

    if total == 0:
        return "No articles are available for analysis."

    # Find the most frequent category
    if category_counts:
        main_category = max(
            category_counts,
            key=category_counts.get
        )
        category_total = category_counts[main_category]
        category_percentage = (category_total / total) * 100
    else:
        main_category = "Unknown"
        category_percentage = 0

    # Find the most frequently mentioned tool
    if tool_counts:
        main_tool = max(tool_counts, key=tool_counts.get)
        tool_total = tool_counts[main_tool]
    else:
        main_tool = "Unknown"
        tool_total = 0

    # Find the most frequent source
    if source_counts:
        main_source = max(source_counts, key=source_counts.get)
        source_total = source_counts[main_source]
    else:
        main_source = "Unknown"
        source_total = 0

    summary = (
        f"The monitoring system collected {total} articles. "
        f"The most common category is {main_category}, "
        f"representing {category_percentage:.1f}% of all articles. "
        f"{main_tool} is the most frequently identified tool "
        f"with {tool_total} articles. "
        f"The main information source is {main_source} "
        f"with {source_total} articles."
    )

    return summary
