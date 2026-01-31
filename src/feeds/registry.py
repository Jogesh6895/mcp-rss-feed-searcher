"""
Feed Registry System

This module provides a registry system for managing multiple RSS feed sources.
It allows dynamic discovery and access to all available feed sources, making it
easy to add new feeds without modifying the core search logic.

The registry pattern enables:
- Dynamic feed discovery
- Unified interface to all feeds
- Easy addition of new feed sources
- Multi-source searching

Author: Assistant
Date: 2026-01-31
"""

from typing import List, Dict, Any, Type, Optional
from .base import BaseFeed, FeedItem


class FeedRegistry:
    """
    Registry for managing RSS feed sources.

    This class maintains a registry of all available feed sources and
    provides methods to access them individually or search across multiple
    sources simultaneously.

    The registry is designed to be extensible - new feeds can be added
    at runtime or during initialization.

    Example:
        >>> registry = FeedRegistry()
        >>> registry.register(FreeCodeCampNewsFeed())
        >>> registry.register(BingNewsFeed())
        >>>
        >>> # Get all registered feeds
        >>> feeds = registry.get_all_feeds()
        >>>
        >>> # Search specific feed
        >>> results = registry.search_feed("freecodecamp_news", "python")
        >>>
        >>> # Search all feeds
        >>> all_results = registry.search_all("python", max_results=10)
    """

    def __init__(self):
        """
        Initialize an empty feed registry.
        """
        # Dictionary mapping feed names to feed instances
        self._feeds: Dict[str, BaseFeed] = {}

    def register(self, feed: BaseFeed) -> None:
        """
        Register a feed source with the registry.

        Args:
            feed (BaseFeed): Feed instance to register

        Raises:
            ValueError: If a feed with the same name is already registered

        Example:
            >>> registry = FeedRegistry()
            >>> registry.register(FreeCodeCampNewsFeed())
            >>> registry.register(BingNewsFeed())
        """
        feed_name = feed.name

        if feed_name in self._feeds:
            raise ValueError(f"Feed '{feed_name}' is already registered")

        self._feeds[feed_name] = feed

    def unregister(self, feed_name: str) -> bool:
        """
        Unregister a feed source from the registry.

        Args:
            feed_name (str): Name of the feed to unregister

        Returns:
            bool: True if feed was found and removed, False otherwise

        Example:
            >>> registry.unregister("bing_news")
            True
        """
        if feed_name in self._feeds:
            del self._feeds[feed_name]
            return True
        return False

    def get_feed(self, feed_name: str) -> Optional[BaseFeed]:
        """
        Get a specific feed by name.

        Args:
            feed_name (str): Name of the feed to retrieve

        Returns:
            Optional[BaseFeed]: Feed instance if found, None otherwise

        Example:
            >>> feed = registry.get_feed("freecodecamp_news")
            >>> if feed:
            ...     print(feed.display_name)
            'FreeCodeCamp News'
        """
        return self._feeds.get(feed_name)

    def get_all_feeds(self) -> List[BaseFeed]:
        """
        Get all registered feeds.

        Returns:
            List[BaseFeed]: List of all registered feed instances

        Example:
            >>> feeds = registry.get_all_feeds()
            >>> len(feeds)
            3
        """
        return list(self._feeds.values())

    def get_feed_names(self) -> List[str]:
        """
        Get names of all registered feeds.

        Returns:
            List[str]: List of feed names

        Example:
            >>> names = registry.get_feed_names()
            >>> names
            ['freecodecamp_news', 'freecodecamp_youtube', 'bing_news']
        """
        return list(self._feeds.keys())

    def get_feed_info(self) -> List[Dict[str, str]]:
        """
        Get information about all registered feeds.

        Returns:
            List[Dict[str, str]]: List of feed metadata dictionaries

        Example:
            >>> info_list = registry.get_feed_info()
            >>> info_list[0]["display_name"]
            'FreeCodeCamp News'
        """
        return [feed.get_info() for feed in self._feeds.values()]

    def search_feed(
        self, feed_name: str, query: str, max_results: int = 5
    ) -> List[FeedItem]:
        """
        Search a specific feed by name.

        Args:
            feed_name (str): Name of the feed to search
            query (str): Search query
            max_results (int): Maximum results to return (default: 5)

        Returns:
            List[FeedItem]: Search results (empty if feed not found or no matches)

        Raises:
            ValueError: If the specified feed is not registered

        Example:
            >>> results = registry.search_feed("bing_news", "technology", max_results=3)
            >>> len(results) <= 3
            True
        """
        feed = self.get_feed(feed_name)

        if feed is None:
            raise ValueError(f"Feed '{feed_name}' is not registered")

        return feed.search(query, max_results)

    def search_multiple(
        self, feed_names: List[str], query: str, max_results: int = 5
    ) -> Dict[str, List[FeedItem]]:
        """
        Search multiple specific feeds.

        Args:
            feed_names (List[str]): List of feed names to search
            query (str): Search query
            max_results (int): Maximum results per feed (default: 5)

        Returns:
            Dict[str, List[FeedItem]]: Dictionary mapping feed names to results

        Example:
            >>> results = registry.search_multiple(
            ...     ["freecodecamp_news", "bing_news"],
            ...     "python"
            ... )
            >>> len(results["freecodecamp_news"]) > 0
            True
        """
        results = {}

        for feed_name in feed_names:
            try:
                feed_results = self.search_feed(feed_name, query, max_results)
                results[feed_name] = feed_results
            except ValueError:
                # Skip feeds that aren't registered
                results[feed_name] = []

        return results

    def search_all(self, query: str, max_results: int = 5) -> Dict[str, List[FeedItem]]:
        """
        Search all registered feeds.

        This is a convenience method that searches every registered feed
        and returns results organized by feed name.

        Args:
            query (str): Search query
            max_results (int): Maximum results per feed (default: 5)

        Returns:
            Dict[str, List[FeedItem]]: Dictionary mapping feed names to results

        Example:
            >>> all_results = registry.search_all("machine learning", max_results=3)
            >>> for feed_name, items in all_results.items():
            ...     print(f"{feed_name}: {len(items)} results")
        """
        return self.search_multiple(self.get_feed_names(), query, max_results)

    def is_registered(self, feed_name: str) -> bool:
        """
        Check if a feed is registered.

        Args:
            feed_name (str): Name of the feed to check

        Returns:
            bool: True if feed is registered, False otherwise

        Example:
            >>> registry.is_registered("freecodecamp_news")
            True
            >>> registry.is_registered("unknown_feed")
            False
        """
        return feed_name in self._feeds

    def count(self) -> int:
        """
        Get the number of registered feeds.

        Returns:
            int: Number of registered feeds

        Example:
            >>> registry.count()
            3
        """
        return len(self._feeds)


# Global registry instance
# This can be imported and used throughout the application
_global_registry: Optional[FeedRegistry] = None


def get_global_registry() -> FeedRegistry:
    """
    Get the global feed registry instance.

    This function returns a singleton registry instance that can be
    used across the application. The registry is created on first call.

    Returns:
        FeedRegistry: Global registry instance

    Example:
        >>> registry = get_global_registry()
        >>> registry.register(FreeCodeCampNewsFeed())
    """
    global _global_registry

    if _global_registry is None:
        _global_registry = FeedRegistry()

    return _global_registry


def reset_global_registry() -> None:
    """
    Reset the global registry (useful for testing).

    This clears all registered feeds from the global registry.
    Use with caution in production code.
    """
    global _global_registry
    _global_registry = None
