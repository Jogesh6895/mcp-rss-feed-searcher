"""
MCP RSS Feed Searcher - Main Entry Point

This is the main entry point for the MCP RSS Feed Searcher.
It provides a command-line interface to run the RSS feed MCP server
in different transport modes: STDIO or HTTP.

Usage:
    python main.py                           # Run in STDIO mode (default)
    python main.py --mode stdio              # Run in STDIO mode explicitly
    python main.py --mode http --port 8003   # Run in HTTP mode
    python main.py --help                    # Show all available options

Author: Assistant
Date: 2026-01-31
"""

import argparse
import sys
from typing import Optional

# Import MCP server
from src.mcp_server import create_mcp_server


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure the argument parser for CLI.

    Returns:
        argparse.ArgumentParser: Configured argument parser
    """
    parser = argparse.ArgumentParser(
        prog="mcp-rss-feed-searcher",
        description="MCP RSS Feed Searcher - Search across multiple RSS feeds via MCP",
        epilog="""
Examples:
  # Run in STDIO mode (default) - for MCP Inspector testing
  python main.py
  
  # Run in STDIO mode explicitly
  python main.py --mode stdio
  
  # Run in HTTP mode on default port
  python main.py --mode http
  
  # Run in HTTP mode on custom host/port
  python main.py --mode http --host 0.0.0.0 --port 9000

Testing with MCP Inspector:
  STDIO mode:  npx @modelcontextprotocol/inspector python main.py --mode stdio
  HTTP mode:   python main.py --mode http &
               npx @modelcontextprotocol/inspector http://localhost:8003/mcp

Available MCP Tools:
  - list_feeds: List all available RSS feed sources
  - search_feed: Search a specific feed by name
  - search_all_feeds: Search all feeds at once
  - search_multiple_feeds: Search specific multiple feeds

Available Feeds:
  - freecodecamp_news: FreeCodeCamp programming tutorials and articles
  - freecodecamp_youtube: FreeCodeCamp YouTube videos
  - bing_news: Latest news from Bing search
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Transport mode selection
    parser.add_argument(
        "--mode",
        type=str,
        choices=["stdio", "http"],
        default="stdio",
        help="Transport mode to use (default: stdio). "
        "stdio: Standard input/output for CLI integration. "
        "http: HTTP server for web integration.",
    )

    # HTTP specific arguments
    parser.add_argument(
        "--host",
        type=str,
        default="localhost",
        help="Host address for HTTP mode (default: localhost)",
    )

    parser.add_argument(
        "--port",
        type=int,
        default=8003,
        help="Port number for HTTP mode (default: 8003)",
    )

    # Server configuration
    parser.add_argument(
        "--name",
        type=str,
        default="RSS Feed Searcher",
        help="Custom server name (optional)",
    )

    # Version
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version="%(prog)s 1.0.0",
        help="Show version information",
    )

    return parser


def validate_arguments(args: argparse.Namespace) -> tuple[bool, Optional[str]]:
    """
    Validate command-line arguments.

    Args:
        args (argparse.Namespace): Parsed command-line arguments

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    # Validate port range
    if args.port < 1 or args.port > 65535:
        return (
            False,
            f"Invalid port number: {args.port}. Port must be between 1 and 65535.",
        )

    # Warn about ignored arguments in stdio mode
    if args.mode == "stdio":
        if args.host != "localhost":
            print("Warning: --host is ignored in stdio mode", file=sys.stderr)
        if args.port != 8003:
            print("Warning: --port is ignored in stdio mode", file=sys.stderr)

    return True, None


def run_stdio_mode(server_name: str) -> None:
    """
    Run the MCP server in STDIO mode.

    Args:
        server_name (str): Name for the MCP server
    """
    try:
        # Create MCP server with default feeds
        mcp = create_mcp_server(server_name=server_name)

        # Log startup information to stderr (stdout is used for MCP protocol)
        print(f"Starting {server_name} in STDIO mode...", file=sys.stderr)
        print("Available feeds:", file=sys.stderr)
        print("  - freecodecamp_news: Programming tutorials", file=sys.stderr)
        print("  - freecodecamp_youtube: YouTube videos", file=sys.stderr)
        print("  - bing_news: Latest news", file=sys.stderr)
        print("\nUse Ctrl+C to stop the server.", file=sys.stderr)
        print("Ready for MCP connections via stdin/stdout.\n", file=sys.stderr)

        # Run in STDIO mode (default for FastMCP)
        mcp.run()

    except KeyboardInterrupt:
        print("\nServer stopped by user (Ctrl+C)", file=sys.stderr)
        sys.exit(0)
    except Exception as e:
        print(f"Error running server: {str(e)}", file=sys.stderr)
        sys.exit(1)


def run_http_mode(host: str, port: int, server_name: str) -> None:
    """
    Run the MCP server in HTTP mode.

    Args:
        host (str): Host address
        port (int): Port number
        server_name (str): Name for the MCP server
    """
    try:
        # Create MCP server with default feeds
        mcp = create_mcp_server(server_name=server_name)

        # Log startup information
        print(f"Starting {server_name} in HTTP mode...", file=sys.stderr)
        print(f"Server listening on http://{host}:{port}", file=sys.stderr)
        print(f"MCP endpoint: http://{host}:{port}/mcp", file=sys.stderr)
        print("\nAvailable feeds:", file=sys.stderr)
        print("  - freecodecamp_news: Programming tutorials", file=sys.stderr)
        print("  - freecodecamp_youtube: YouTube videos", file=sys.stderr)
        print("  - bing_news: Latest news", file=sys.stderr)
        print("\nUse Ctrl+C to stop the server.", file=sys.stderr)

        # Run in HTTP mode
        mcp.run(transport="http", host=host, port=port)

    except KeyboardInterrupt:
        print(f"\nServer stopped by user (Ctrl+C)", file=sys.stderr)
        sys.exit(0)
    except Exception as e:
        print(f"Error running HTTP server: {str(e)}", file=sys.stderr)
        sys.exit(1)


def main() -> int:
    """
    Main entry point for the MCP RSS Feed Searcher.

    Returns:
        int: Exit code (0 for success, non-zero for errors)
    """
    # Create parser and parse arguments
    parser = create_parser()
    args = parser.parse_args()

    # Validate arguments
    is_valid, error_message = validate_arguments(args)
    if not is_valid:
        print(f"Error: {error_message}", file=sys.stderr)
        parser.print_help()
        return 1

    try:
        # Run the appropriate mode
        if args.mode == "stdio":
            run_stdio_mode(server_name=args.name)
        elif args.mode == "http":
            run_http_mode(host=args.host, port=args.port, server_name=args.name)

        return 0

    except Exception as e:
        print(f"Fatal error: {str(e)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
