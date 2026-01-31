"""
RSS Feeds Package

This package contains all RSS feed source implementations for the
MCP RSS Feed Searcher. It provides an extensible architecture where
new feed sources can be added by creating modules that extend BaseFeed.

Available Feeds:
- FreeCodeCampNewsFeed: Programming tutorials and tech articles
- FreeCodeCampYouTubeFeed: Programming videos and courses
- BingNewsFeed: Latest news from Bing search

Usage:
    >>> from src.feeds import FreeCodeCampNewsFeed, BingNewsFeed
    >>> from src.feeds import get_global_registry
    >>>
    >>> # Create feeds
    >>> fcc_news = FreeCodeCampNewsFeed()
    >>> bing = BingNewsFeed()
    >>>
    >>> # Register in global registry
    >>> registry = get_global_registry()
    >>> registry.register(fcc_news)
    >>> registry.register(bing)
    >>>
    >>> # Search all feeds
    >>> results = registry.search_all("python", max_results=5)

Adding New Feeds:
    1. Create a new module in src/feeds/ (e.g., my_feed.py)
    2. Extend BaseFeed class
    3. Import and register in this __init__.py

    See CONTRIBUTING.md for detailed instructions.

Author: Assistant
Date: 2026-01-31
"""

# Import base classes
from .base import BaseFeed, FeedItem

# Import feed registry
from .registry import FeedRegistry, get_global_registry, reset_global_registry

# Import feed implementations
from .freecodecamp import FreeCodeCampNewsFeed, FreeCodeCampYouTubeFeed
from .bing_news import BingNewsFeed

# Import additional feeds as they are added
# from .github import GitHubTrendingFeed  # Example future feed

__all__ = [
    # Base classes
    "BaseFeed",
    "FeedItem",
    # Registry
    "FeedRegistry",
    "get_global_registry",
    "reset_global_registry",
    # Feed implementations
    "FreeCodeCampNewsFeed",
    "FreeCodeCampYouTubeFeed",
    "BingNewsFeed",
]


def register_default_feeds() -> FeedRegistry:
    """
    Register all default feeds in the global registry.

    This function creates a global registry with all built-in feeds
    pre-registered. It's the recommended way to initialize the feed
    system for most use cases.

    Returns:
        FeedRegistry: Global registry with default feeds registered

    Example:
        >>> registry = register_default_feeds()
        >>> registry.count()
        3
        >>> results = registry.search_all("python")
    """
    registry = get_global_registry()

    # Register FreeCodeCamp feeds
    registry.register(FreeCodeCampNewsFeed())
    registry.register(FreeCodeCampYouTubeFeed())

    # Register Bing News feed
    registry.register(BingNewsFeed())

    return registry
