"""
Base Feed Class for RSS Feed Searcher

This module defines the abstract base class that all RSS feed sources must implement.
It provides a common interface for searching feeds, making it easy to add new sources
by simply extending this base class.

The extensible design allows contributors to add new feed sources by:
1. Creating a new module in src/feeds/
2. Extending BaseFeed class
3. Implementing the required methods
4. Registering the feed in the feed registry

Author: Assistant
Date: 2026-01-31
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class FeedItem:
    """
    Data class representing a single feed item/search result.

    This standardized structure ensures all feed sources return
    consistent data that can be easily consumed by the MCP server.

    Attributes:
        title (str): Title of the feed item
        url (str): URL/link to the full content
        description (Optional[str]): Short description or summary (may be None)
        published (Optional[str]): Publication date as string (may be None)
        source (str): Name of the feed source (e.g., "freecodecamp", "bing_news")
        author (Optional[str]): Author name if available (may be None)

    Example:
        >>> item = FeedItem(
        ...     title="Python Tutorial",
        ...     url="https://example.com/tutorial",
        ...     description="Learn Python basics",
        ...     published="2026-01-31",
        ...     source="freecodecamp"
        ... )
    """

    title: str
    url: str
    description: Optional[str] = None
    published: Optional[str] = None
    source: str = ""
    author: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert FeedItem to dictionary for JSON serialization.

        Returns:
            Dict[str, Any]: Dictionary representation of the feed item
        """
        return {
            "title": self.title,
            "url": self.url,
            "description": self.description,
            "published": self.published,
            "source": self.source,
            "author": self.author,
        }


class BaseFeed(ABC):
    """
    Abstract base class for all RSS feed sources.

    Any new feed source must extend this class and implement the
    abstract methods. This ensures a consistent interface across
    all feed sources.

    To create a new feed source:

    1. Create a new file in src/feeds/ (e.g., my_feed.py)
    2. Extend BaseFeed:

       class MyFeed(BaseFeed):
           @property
           def name(self) -> str:
               return "my_feed"

           @property
           def display_name(self) -> str:
               return "My Custom Feed"

           def get_feed_url(self) -> str:
               return "https://example.com/feed.xml"

           def search(self, query: str, max_results: int) -> List[FeedItem]:
               # Implementation here
               pass

    3. Register in src/feeds/__init__.py

    Example:
        >>> feed = MyFeed()
        >>> results = feed.search("python", max_results=5)
        >>> for item in results:
        ...     print(f"{item.title}: {item.url}")
    """

    def __init__(self):
        """
        Initialize the feed source.

        Subclasses can override this to initialize any required
        resources (e.g., API clients, caches).
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Get the unique identifier name for this feed.

        This should be a lowercase, snake_case identifier used
        for registering and referencing the feed.

        Returns:
            str: Unique feed identifier (e.g., "freecodecamp", "bing_news")

        Example:
            >>> feed.name
            'freecodecamp'
        """
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        """
        Get the human-readable display name for this feed.

        This is used in user interfaces and documentation.

        Returns:
            str: Human-readable name (e.g., "FreeCodeCamp News")

        Example:
            >>> feed.display_name
            'FreeCodeCamp News'
        """
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """
        Get a brief description of this feed source.

        This helps users understand what content this feed provides.

        Returns:
            str: Description of the feed content

        Example:
            >>> feed.description
            'Programming tutorials and tech news from FreeCodeCamp'
        """
        pass

    @abstractmethod
    def get_feed_url(self) -> str:
        """
        Get the RSS feed URL for this source.

        Returns:
            str: Full URL to the RSS feed

        Example:
            >>> feed.get_feed_url()
            'https://www.freecodecamp.org/news/rss/'
        """
        pass

    @abstractmethod
    def search(self, query: str, max_results: int = 5) -> List[FeedItem]:
        """
        Search the feed for items matching the query.

        This is the main method that must be implemented by all
        feed sources. It should:
        1. Fetch the RSS feed
        2. Parse the feed entries
        3. Filter entries based on the query
        4. Return up to max_results matching items

        Args:
            query (str): Search query string (case-insensitive search recommended)
            max_results (int): Maximum number of results to return (default: 5)

        Returns:
            List[FeedItem]: List of matching feed items (may be empty)

        Raises:
            Exception: If feed fetching or parsing fails (should be caught by caller)

        Example:
            >>> results = feed.search("python tutorial", max_results=3)
            >>> len(results)
            3
            >>> results[0].title
            'Python Tutorial for Beginners'
        """
        pass

    def validate_query(self, query: str) -> bool:
        """
        Validate the search query.

        Override this method to implement custom query validation.
        Default implementation checks for non-empty string.

        Args:
            query (str): Query string to validate

        Returns:
            bool: True if query is valid, False otherwise

        Example:
            >>> feed.validate_query("")
            False
            >>> feed.validate_query("python")
            True
        """
        return isinstance(query, str) and len(query.strip()) > 0

    def format_results(self, items: List[FeedItem]) -> List[Dict[str, Any]]:
        """
        Format a list of FeedItem objects for output.

        This utility method converts FeedItem objects to dictionaries,
        making them suitable for JSON serialization and MCP responses.

        Args:
            items (List[FeedItem]): List of feed items to format

        Returns:
            List[Dict[str, Any]]: List of formatted dictionaries

        Example:
            >>> items = feed.search("python", max_results=2)
            >>> formatted = feed.format_results(items)
            >>> formatted[0]["title"]
            'Python Tutorial'
        """
        return [item.to_dict() for item in items]

    def get_info(self) -> Dict[str, str]:
        """
        Get information about this feed source.

        Returns a dictionary with metadata about the feed,
        useful for documentation and discovery.

        Returns:
            Dict[str, str]: Feed metadata including name, display_name,
                          description, and feed_url

        Example:
            >>> info = feed.get_info()
            >>> info["name"]
            'freecodecamp'
            >>> info["display_name"]
            'FreeCodeCamp News'
        """
        return {
            "name": self.name,
            "display_name": self.display_name,
            "description": self.description,
            "feed_url": self.get_feed_url(),
        }
