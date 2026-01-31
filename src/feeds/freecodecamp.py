"""
FreeCodeCamp RSS Feed Module

This module provides RSS feed search functionality for FreeCodeCamp content,
including both the news website and YouTube channel feeds.

Feed Sources:
- FreeCodeCamp News: Programming tutorials and tech articles
- FreeCodeCamp YouTube: Video tutorials and courses

Author: Assistant
Date: 2026-01-31
"""

import feedparser
from typing import List
from .base import BaseFeed, FeedItem


class FreeCodeCampNewsFeed(BaseFeed):
    """
    FreeCodeCamp News RSS feed source.

    Provides search functionality for FreeCodeCamp's programming tutorials,
    tech news, and educational articles.

    Feed URL: https://www.freecodecamp.org/news/rss/

    Example:
        >>> feed = FreeCodeCampNewsFeed()
        >>> results = feed.search("python", max_results=3)
        >>> for item in results:
        ...     print(f"{item.title}\n{item.url}\n")
    """

    @property
    def name(self) -> str:
        """Unique identifier for this feed."""
        return "freecodecamp_news"

    @property
    def display_name(self) -> str:
        """Human-readable name."""
        return "FreeCodeCamp News"

    @property
    def description(self) -> str:
        """Brief description of feed content."""
        return "Programming tutorials, tech news, and educational articles from FreeCodeCamp"

    def get_feed_url(self) -> str:
        """RSS feed URL for FreeCodeCamp News."""
        return "https://www.freecodecamp.org/news/rss/"

    def search(self, query: str, max_results: int = 5) -> List[FeedItem]:
        """
        Search FreeCodeCamp News feed for articles matching the query.

        Searches both article titles and descriptions for matches.

        Args:
            query (str): Search query (case-insensitive)
            max_results (int): Maximum number of results to return

        Returns:
            List[FeedItem]: Matching articles (may be empty)

        Example:
            >>> results = feed.search("javascript tutorial")
            >>> len(results) > 0
            True
        """
        if not self.validate_query(query):
            return []

        query_lower = query.lower()
        results = []

        try:
            feed = feedparser.parse(self.get_feed_url())

            for entry in feed.entries:
                title = entry.get("title", "")
                description = entry.get("description", "")

                # Search in title and description
                if query_lower in title.lower() or query_lower in description.lower():
                    item = FeedItem(
                        title=title,
                        url=entry.get("link", ""),
                        description=description[:200] + "..."
                        if len(description) > 200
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
            print(f"Error fetching FreeCodeCamp News feed: {e}")
            return []

        return results


class FreeCodeCampYouTubeFeed(BaseFeed):
    """
    FreeCodeCamp YouTube channel RSS feed source.

    Provides search functionality for FreeCodeCamp's YouTube video content,
    including programming tutorials, courses, and tech discussions.

    Feed URL: YouTube channel RSS feed

    Example:
        >>> feed = FreeCodeCampYouTubeFeed()
        >>> results = feed.search("react course", max_results=3)
        >>> for video in results:
        ...     print(f"{video.title}\n{video.url}\n")
    """

    # FreeCodeCamp YouTube channel ID
    CHANNEL_ID = "UC8butISFwT-Wl7EV0hUK0BQ"

    @property
    def name(self) -> str:
        """Unique identifier for this feed."""
        return "freecodecamp_youtube"

    @property
    def display_name(self) -> str:
        """Human-readable name."""
        return "FreeCodeCamp YouTube"

    @property
    def description(self) -> str:
        """Brief description of feed content."""
        return "Programming tutorials, courses, and tech videos from FreeCodeCamp's YouTube channel"

    def get_feed_url(self) -> str:
        """RSS feed URL for FreeCodeCamp YouTube channel."""
        return f"https://www.youtube.com/feeds/videos.xml?channel_id={self.CHANNEL_ID}"

    def search(self, query: str, max_results: int = 5) -> List[FeedItem]:
        """
        Search FreeCodeCamp YouTube feed for videos matching the query.

        Searches video titles for matches.

        Args:
            query (str): Search query (case-insensitive)
            max_results (int): Maximum number of results to return

        Returns:
            List[FeedItem]: Matching videos (may be empty)

        Example:
            >>> results = feed.search("python beginner")
            >>> len(results) > 0
            True
        """
        if not self.validate_query(query):
            return []

        query_lower = query.lower()
        results = []

        try:
            feed = feedparser.parse(self.get_feed_url())

            for entry in feed.entries:
                title = entry.get("title", "")

                # Search only in title for YouTube videos
                if query_lower in title.lower():
                    item = FeedItem(
                        title=title,
                        url=entry.get("link", ""),
                        description=None,  # YouTube RSS doesn't provide descriptions
                        published=entry.get("published", None),
                        source=self.name,
                        author=entry.get("author", "FreeCodeCamp"),
                    )
                    results.append(item)

                    if len(results) >= max_results:
                        break

        except Exception as e:
            # Log error but return empty list gracefully
            print(f"Error fetching FreeCodeCamp YouTube feed: {e}")
            return []

        return results
