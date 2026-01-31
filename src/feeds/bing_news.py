"""
Bing News RSS Feed Module

This module provides RSS feed search functionality for Bing News,
allowing users to search for latest news articles across various topics.

Unlike specific source feeds (like FreeCodeCamp), Bing News is a
search-based feed that generates RSS results dynamically based on
the provided query.

Author: Assistant
Date: 2026-01-31
"""

import feedparser
from urllib.parse import urlencode
from typing import List
from .base import BaseFeed, FeedItem


class BingNewsFeed(BaseFeed):
    """
    Bing News RSS feed source.

    Provides search functionality for latest news articles using
    Bing's RSS news search feature. This is a dynamic feed that
    generates results based on the search query.

    Note: This feed uses Bing's public RSS endpoint which may have
    rate limits. For production use, consider implementing caching
    and error handling.

    Example:
        >>> feed = BingNewsFeed()
        >>> results = feed.search("artificial intelligence", max_results=5)
        >>> for item in results:
        ...     print(f"{item.title}\n{item.description[:100]}...\n{item.url}\n")
    """

    # Bing News RSS search endpoint
    BASE_URL = "https://www.bing.com/news/search"

    @property
    def name(self) -> str:
        """Unique identifier for this feed."""
        return "bing_news"

    @property
    def display_name(self) -> str:
        """Human-readable name."""
        return "Bing News"

    @property
    def description(self) -> str:
        """Brief description of feed content."""
        return "Latest news articles from Bing News search"

    def get_feed_url(self) -> str:
        """
        Get the base RSS feed URL for Bing News.

        Note: Bing News requires a query parameter, so this returns
        the base URL. The actual search URL is constructed in search().

        Returns:
            str: Base URL for Bing News RSS
        """
        return self.BASE_URL

    def build_search_url(self, query: str) -> str:
        """
        Build the RSS feed URL with search query parameters.

        Args:
            query (str): Search query

        Returns:
            str: Full URL with query parameters

        Example:
            >>> feed.build_search_url("python programming")
            'https://www.bing.com/news/search?format=RSS&q=python+programming'
        """
        params = {"format": "RSS", "q": query}
        query_string = urlencode(params, doseq=True)
        return f"{self.BASE_URL}?{query_string}"

    def search(self, query: str, max_results: int = 5) -> List[FeedItem]:
        """
        Search Bing News for articles matching the query.

        Fetches RSS feed from Bing News with the provided search query
        and returns matching articles.

        Args:
            query (str): Search query (case-insensitive)
            max_results (int): Maximum number of results to return

        Returns:
            List[FeedItem]: Matching news articles (may be empty)

        Example:
            >>> results = feed.search("climate change", max_results=3)
            >>> len(results) <= 3
            True
            >>> results[0].source
            'bing_news'
        """
        if not self.validate_query(query):
            return []

        results = []

        try:
            search_url = self.build_search_url(query)
            feed = feedparser.parse(search_url)

            for entry in feed.entries:
                title = entry.get("title", "")
                description = entry.get("description", "")
                link = entry.get("link", "")

                # Bing News entries should have titles
                if title:
                    item = FeedItem(
                        title=title,
                        url=link,
                        description=description[:300] + "..."
                        if len(description) > 300
                        else description,
                        published=entry.get("published", None),
                        source=self.name,
                        author=entry.get("author", None),
                    )
                    results.append(item)

                    if len(results) >= max_results:
                        break

        except Exception as e:
            # Log error but return empty list gracefully
            print(f"Error fetching Bing News feed: {e}")
            return []

        return results

    def get_info(self) -> dict:
        """
        Get information about this feed source.

        Overrides base method to indicate this is a search-based feed
        rather than a static feed URL.

        Returns:
            dict: Feed metadata
        """
        info = super().get_info()
        info["search_based"] = "true"
        info["note"] = "This feed generates results dynamically based on search queries"
        return info
