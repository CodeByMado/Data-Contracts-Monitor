
from collections import Counter


def count_articles(items):
    """
    Calculate the total number of articles.
    """
    return len(items)


def count_by_category(items):
    """
    Count the number of articles in each category.
    """
    categories = [
        item.get("category")
        for item in items
        if item.get("category")
    ]

    return dict(Counter(categories))


def count_by_tool(items):
    """
    Count the number of articles mentioning each tool.
    Ignore articles without an identified tool.
    """
    tools = [
        item.get("tool")
        for item in items
        if item.get("tool")
    ]

    return dict(Counter(tools))


def count_by_source(items):
    """
    Count the number of articles from each source.
    """
    sources = [
        item.get("source_type")
        for item in items
        if item.get("source_type")
    ]

    return dict(Counter(sources))
