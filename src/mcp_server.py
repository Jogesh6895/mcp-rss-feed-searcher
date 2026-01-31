"""
MCP Server with Multi-Source RSS Feed Search

This module provides an MCP (Model Context Protocol) server implementation
that allows searching across multiple RSS feed sources through a unified
interface. It supports both single-source and multi-source searching.

The server uses the feed registry system to discover and search across
all available feed sources dynamically.

Author: Assistant
Date: 2026-01-31
"""

import json
from typing import List, Dict, Any, Optional
from fastmcp import FastMCP
from .feeds import FeedRegistry, register_default_feeds, FeedItem


def create_mcp_server(
    registry: Optional[FeedRegistry] = None, server_name: str = "RSS Feed Searcher"
) -> FastMCP:
    """
    Create and configure the MCP server with RSS feed search tools.

    This function creates a FastMCP server instance and registers all
    available RSS feed search tools. It supports searching individual
    feeds or all feeds at once.

    Args:
        registry (Optional[FeedRegistry]): Feed registry to use. If None,
            creates a new registry with default feeds.
        server_name (str): Name for the MCP server.

    Returns:
        FastMCP: Configured MCP server with feed search tools

    Example:
        >>> mcp = create_mcp_server()
        >>> mcp.run()  # Run in STDIO mode

        >>> # Or with custom registry
        >>> registry = FeedRegistry()
        >>> registry.register(MyCustomFeed())
        >>> mcp = create_mcp_server(registry=registry)
    """
    # Use provided registry or create default one
    if registry is None:
        registry = register_default_feeds()

    # Create MCP server
    mcp = FastMCP(name=server_name)

    # Register tools
    _register_list_feeds_tool(mcp, registry)
    _register_search_feed_tool(mcp, registry)
    _register_search_all_feeds_tool(mcp, registry)
    _register_search_multiple_feeds_tool(mcp, registry)

    return mcp


def _register_list_feeds_tool(mcp: FastMCP, registry: FeedRegistry) -> None:
    """
    Register the 'list_feeds' tool with the MCP server.

    This tool returns information about all available feed sources.
    """

    @mcp.tool(
        name="list_feeds",
        description="List all available RSS feed sources with their information",
        tags={"feeds", "discovery", "info"},
    )
    def list_feeds() -> str:
        """
        List all available RSS feed sources.

        Returns a JSON string containing information about all registered
        feed sources, including their names, display names, and descriptions.

        Returns:
            str: JSON string with feed information

        Example:
            >>> result = list_feeds()
            >>> # Returns: [{"name": "freecodecamp_news", "display_name": "...", ...}]
        """
        feed_info = registry.get_feed_info()
        return json.dumps(feed_info, indent=2)


def _register_search_feed_tool(mcp: FastMCP, registry: FeedRegistry) -> None:
    """
    Register the 'search_feed' tool with the MCP server.

    This tool searches a specific feed source by name.
    """

    @mcp.tool(
        name="search_feed",
        description="Search a specific RSS feed source for content matching the query",
        tags={"search", "feed", "query"},
    )
    def search_feed(feed_name: str, query: str, max_results: int = 5) -> str:
        """
        Search a specific RSS feed for items matching the query.

        Args:
            feed_name (str): Name of the feed to search (e.g., 'freecodecamp_news',
                'freecodecamp_youtube', 'bing_news')
            query (str): Search query string
            max_results (int): Maximum number of results to return (default: 5)

        Returns:
            str: JSON string with search results

        Example:
            >>> result = search_feed("freecodecamp_news", "python tutorial", 3)
            >>> # Returns: [{"title": "...", "url": "...", ...}]
        """
        try:
            # Validate max_results
            if max_results < 1:
                max_results = 1
            elif max_results > 20:
                max_results = 20  # Cap at 20 to prevent abuse

            # Search the specific feed
            results = registry.search_feed(feed_name, query, max_results)

            # Convert to dictionaries for JSON serialization
            results_dict = [item.to_dict() for item in results]

            return json.dumps(
                {
                    "feed": feed_name,
                    "query": query,
                    "count": len(results_dict),
                    "results": results_dict,
                },
                indent=2,
            )

        except ValueError as e:
            # Feed not found
            return json.dumps(
                {"error": str(e), "available_feeds": registry.get_feed_names()},
                indent=2,
            )
        except Exception as e:
            # Other errors
            return json.dumps({"error": f"Search failed: {str(e)}"}, indent=2)


def _register_search_all_feeds_tool(mcp: FastMCP, registry: FeedRegistry) -> None:
    """
    Register the 'search_all_feeds' tool with the MCP server.

    This tool searches all available feed sources at once.
    """

    @mcp.tool(
        name="search_all_feeds",
        description="Search all available RSS feed sources for content matching the query",
        tags={"search", "all", "aggregate", "query"},
    )
    def search_all_feeds(query: str, max_results: int = 5) -> str:
        """
        Search all registered RSS feeds for items matching the query.

        This tool searches across all available feed sources and aggregates
        the results. Useful for broad searches where you want results from
        multiple sources.

        Args:
            query (str): Search query string
            max_results (int): Maximum results per feed (default: 5)

        Returns:
            str: JSON string with aggregated search results organized by feed

        Example:
            >>> result = search_all_feeds("machine learning", 3)
            >>> # Returns: {"freecodecamp_news": [...], "bing_news": [...], ...}
        """
        try:
            # Validate max_results
            if max_results < 1:
                max_results = 1
            elif max_results > 20:
                max_results = 20  # Cap at 20 to prevent abuse

            # Search all feeds
            all_results = registry.search_all(query, max_results)

            # Convert to dictionaries
            results_dict = {}
            total_count = 0

            for feed_name, items in all_results.items():
                items_dict = [item.to_dict() for item in items]
                results_dict[feed_name] = items_dict
                total_count += len(items_dict)

            return json.dumps(
                {
                    "query": query,
                    "total_results": total_count,
                    "feeds_searched": len(all_results),
                    "results_by_feed": results_dict,
                },
                indent=2,
            )

        except Exception as e:
            return json.dumps({"error": f"Search failed: {str(e)}"}, indent=2)


def _register_search_multiple_feeds_tool(mcp: FastMCP, registry: FeedRegistry) -> None:
    """
    Register the 'search_multiple_feeds' tool with the MCP server.

    This tool allows searching specific multiple feeds in one call.
    """

    @mcp.tool(
        name="search_multiple_feeds",
        description="Search multiple specific RSS feed sources for content matching the query",
        tags={"search", "multiple", "query"},
    )
    def search_multiple_feeds(
        feed_names: List[str], query: str, max_results: int = 5
    ) -> str:
        """
        Search multiple specific RSS feeds for items matching the query.

        This tool allows you to specify which feeds to search, giving you
        more control than 'search_all_feeds' but allowing multiple sources
        in one call unlike 'search_feed'.

        Args:
            feed_names (List[str]): List of feed names to search
                (e.g., ["freecodecamp_news", "bing_news"])
            query (str): Search query string
            max_results (int): Maximum results per feed (default: 5)

        Returns:
            str: JSON string with search results organized by feed

        Example:
            >>> result = search_multiple_feeds(
            ...     ["freecodecamp_news", "bing_news"],
            ...     "python",
            ...     max_results=3
            ... )
        """
        try:
            # Validate max_results
            if max_results < 1:
                max_results = 1
            elif max_results > 20:
                max_results = 20  # Cap at 20 to prevent abuse

            # Validate feed_names
            if not feed_names or not isinstance(feed_names, list):
                return json.dumps(
                    {
                        "error": "feed_names must be a non-empty list of feed names",
                        "available_feeds": registry.get_feed_names(),
                    },
                    indent=2,
                )

            # Search multiple feeds
            results = registry.search_multiple(feed_names, query, max_results)

            # Convert to dictionaries
            results_dict = {}
            total_count = 0

            for feed_name, items in results.items():
                items_dict = [item.to_dict() for item in items]
                results_dict[feed_name] = items_dict
                total_count += len(items_dict)

            return json.dumps(
                {
                    "query": query,
                    "total_results": total_count,
                    "feeds_searched": len(results),
                    "results_by_feed": results_dict,
                },
                indent=2,
            )

        except Exception as e:
            return json.dumps({"error": f"Search failed: {str(e)}"}, indent=2)


def get_available_tools() -> List[Dict[str, Any]]:
    """
    Get information about available MCP tools.

    Returns:
        List[Dict[str, Any]]: List of tool descriptions

    Example:
        >>> tools = get_available_tools()
        >>> for tool in tools:
        ...     print(f"{tool['name']}: {tool['description']}")
    """
    return [
        {
            "name": "list_feeds",
            "description": "List all available RSS feed sources",
            "parameters": {},
        },
        {
            "name": "search_feed",
            "description": "Search a specific RSS feed",
            "parameters": {
                "feed_name": "str - Name of the feed",
                "query": "str - Search query",
                "max_results": "int - Max results (default: 5)",
            },
        },
        {
            "name": "search_all_feeds",
            "description": "Search all available feeds",
            "parameters": {
                "query": "str - Search query",
                "max_results": "int - Max results per feed (default: 5)",
            },
        },
        {
            "name": "search_multiple_feeds",
            "description": "Search specific multiple feeds",
            "parameters": {
                "feed_names": "List[str] - List of feed names",
                "query": "str - Search query",
                "max_results": "int - Max results per feed (default: 5)",
            },
        },
    ]
