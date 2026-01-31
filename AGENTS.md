# Agent Instructions: MCP RSS Feed Searcher

## Project Overview

This is an **open-source MCP RSS Feed Searcher** designed to be extensible for community contributions. It searches across multiple RSS feed sources via the Model Context Protocol.

## Project Architecture

```
mcp-rss-feed-searcher/
├── src/
│   ├── feeds/               # Feed source implementations
│   │   ├── base.py         # BaseFeed abstract class
│   │   ├── registry.py     # FeedRegistry for managing feeds
│   │   ├── freecodecamp.py # FreeCodeCamp news & YouTube
│   │   └── bing_news.py    # Bing News search
│   └── mcp_server.py       # MCP server with tools
├── main.py                 # CLI entry point
├── README.md               # User documentation
├── CONTRIBUTING.md         # Contribution guidelines
└── AGENTS.md              # This file
```

## Core Principles

1. **Extensibility First**: New feeds should be easy to add (see CONTRIBUTING.md)
2. **No Breaking Changes**: Maintain backward compatibility
3. **Clear Documentation**: Every feed must be documented
4. **Error Resilience**: Feeds should fail gracefully
5. **No Secrets**: No credentials in code - all feeds use public RSS

## Key Files to Understand

### src/feeds/base.py
- **BaseFeed**: Abstract base class all feeds must extend
- **FeedItem**: Dataclass for standardized feed results
- Key methods: `name`, `display_name`, `description`, `get_feed_url()`, `search()`

### src/feeds/registry.py
- **FeedRegistry**: Manages all feed instances
- Supports: `register()`, `search_feed()`, `search_all()`, `search_multiple()`
- Global registry: `get_global_registry()`

### src/feeds/__init__.py
- Imports all feed classes
- `register_default_feeds()`: Registers built-in feeds
- Add new feeds here when creating them

### src/mcp_server.py
- **create_mcp_server()**: Creates FastMCP instance with tools
- Tools: `list_feeds`, `search_feed`, `search_all_feeds`, `search_multiple_feeds`
- Tools return JSON strings for MCP protocol

## When Working on This Project

### DO
- ✓ Follow the extensible architecture pattern
- ✓ Extend `BaseFeed` for new feed sources
- ✓ Register new feeds in `src/feeds/__init__.py`
- ✓ Add comprehensive docstrings
- ✓ Handle errors gracefully (try/except in search methods)
- ✓ Test with MCP Inspector before committing
- ✓ Update README.md with new feed info
- ✓ Follow code style (black, flake8)
- ✓ Add to CONTRIBUTING.md examples if adding new patterns

### DON'T
- ✗ Break existing feed implementations
- ✗ Remove feeds without deprecation notice
- ✗ Hardcode API keys or credentials (use env vars if needed)
- ✗ Change feed names once published (breaks user queries)
- ✗ Add feeds that require authentication (unless clearly documented)
- ✗ Modify BaseFeed without considering all existing feeds
- ✗ Skip error handling in feed search methods

## Common Tasks

### Adding a New Feed Source

1. **Create feed file** in `src/feeds/your_feed.py`:
   ```python
   from .base import BaseFeed, FeedItem
   
   class YourFeed(BaseFeed):
       @property
       def name(self) -> str:
           return "your_feed"
       # ... implement all required methods
   ```

2. **Register in `src/feeds/__init__.py`**:
   ```python
   from .your_feed import YourFeed
   
   def register_default_feeds():
       registry = get_global_registry()
       # ... existing feeds ...
       registry.register(YourFeed())
       return registry
   ```

3. **Update MCP server** (usually automatic via registry)

4. **Test thoroughly**:
   ```bash
   python main.py --mode stdio
   # Test in MCP Inspector:
   # 1. list_feeds - verify your feed appears
   # 2. search_feed with your feed_name - verify results
   ```

5. **Update documentation**:
   - Add to README.md Available Feeds section
   - Update CONTRIBUTING.md if you added new patterns

### Modifying the Registry

- **Adding new search methods**: Update `FeedRegistry` class in `registry.py`
- **Changing search behavior**: Ensure backward compatibility
- **Adding caching**: Consider adding to registry or individual feeds

### Adding New MCP Tools

Edit `src/mcp_server.py`:
- Create tool function with `@mcp.tool()` decorator
- Follow existing patterns (return JSON strings)
- Add to `get_available_tools()` for documentation
- Test with MCP Inspector

### Handling Feed Errors

All feed `search()` methods should:
```python
def search(self, query: str, max_results: int = 5) -> List[FeedItem]:
    try:
        feed = feedparser.parse(self.get_feed_url())
        # ... search logic ...
    except Exception as e:
        # Log but don't crash
        print(f"Error fetching {self.name} feed: {e}")
        return []  # Return empty list gracefully
```

## Testing Checklist

Before considering work complete:

- [ ] All feeds load without errors
- [ ] `list_feeds` returns correct information
- [ ] `search_feed` works for each feed
- [ ] `search_all_feeds` aggregates results correctly
- [ ] Empty queries return empty results (no crashes)
- [ ] Invalid feed names return helpful error messages
- [ ] MCP Inspector connects successfully
- [ ] HTTP mode works (if applicable)
- [ ] No hardcoded credentials or secrets
- [ ] Documentation is updated

## Dependencies

See `requirements.txt`:
- `fastmcp`: MCP framework
- `feedparser`: RSS feed parsing
- `uvicorn`: HTTP server (for HTTP mode)

## Security Considerations

- **No credentials in code**: All feeds must use public RSS
- **Input validation**: Always validate queries before searching
- **Rate limiting awareness**: Document if feed has rate limits
- **Error messages**: Don't expose internal details in error messages
- **URL validation**: Ensure feed URLs are valid before parsing

## Performance Considerations

- **No caching currently**: Each search fetches fresh feed data
- **Consider adding**: Cache layer in registry for frequently accessed feeds
- **Async support**: Currently synchronous, could add async feeds
- **Result limits**: Enforce max_results to prevent memory issues

## MCP Inspector Commands

### STDIO Mode:
```bash
npx @modelcontextprotocol/inspector python main.py --mode stdio
```

### HTTP Mode:
```bash
# Terminal 1
python main.py --mode http

# Terminal 2
npx @modelcontextprotocol/inspector http://localhost:8003/mcp
```

### Test Commands in Inspector:

**List all feeds:**
```json
{
  "tool": "list_feeds"
}
```

**Search specific feed:**
```json
{
  "tool": "search_feed",
  "arguments": {
    "feed_name": "freecodecamp_news",
    "query": "python",
    "max_results": 3
  }
}
```

**Search all feeds:**
```json
{
  "tool": "search_all_feeds",
  "arguments": {
    "query": "javascript",
    "max_results": 5
  }
}
```

## Open Source Contribution Flow

1. **Issue**: Create issue describing the feed/feature
2. **Discussion**: Discuss approach with maintainers
3. **Implementation**: Follow patterns in CONTRIBUTING.md
4. **Testing**: Verify all tools work correctly
5. **Documentation**: Update README.md and docstrings
6. **PR**: Submit pull request with clear description

## Feed Source Ideas (Future Contributions)

Community members might want to add:
- Reddit programming subreddits
- Hacker News
- Dev.to articles
- GitHub trending repositories
- Product Hunt
- TechCrunch
- ArXiv papers
- Stack Overflow questions

Each should follow the BaseFeed pattern and be registered properly.

## Last Updated

2026-01-31

## Questions?

Refer to CONTRIBUTING.md for detailed contribution guidelines or open an issue.
