# Contributing to MCP RSS Feed Searcher

First off, thank you for considering contributing to MCP RSS Feed Searcher! It's people like you that make this tool better for everyone.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Adding a New Feed Source](#adding-a-new-feed-source)
- [Style Guidelines](#style-guidelines)
- [Commit Messages](#commit-messages)
- [Pull Request Process](#pull-request-process)

## 📜 Code of Conduct

This project and everyone participating in it is governed by our commitment to:
- Being respectful and inclusive
- Welcoming newcomers
- Focusing on constructive feedback
- Accepting responsibility for mistakes

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- A GitHub account

### Fork and Clone

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/yourusername/mcp-rss-feed-searcher.git
   cd mcp-rss-feed-searcher
   ```

3. Add the upstream repository:
   ```bash
   git remote add upstream https://github.com/originalowner/mcp-rss-feed-searcher.git
   ```

## 🎯 How Can I Contribute?

### Reporting Bugs

Before creating a bug report, please:
1. Check if the issue already exists
2. Use the latest version to verify the bug
3. Collect information about the bug (error messages, steps to reproduce)

**When creating a bug report, include:**
- Clear title and description
- Steps to reproduce
- Expected vs actual behavior
- Environment details (Python version, OS)
- Error messages or logs

### Suggesting Enhancements

Enhancement suggestions are welcome! Please:
1. Use a clear, descriptive title
2. Provide a detailed description of the proposed feature
3. Explain why this enhancement would be useful
4. List some examples of how it would be used

### Adding New Feed Sources

This is one of the best ways to contribute! See [Adding a New Feed Source](#adding-a-new-feed-source) section below.

## 🛠️ Development Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt

# For development, also install:
pip install pytest black flake8 mypy
```

### 3. Run Tests

```bash
# Run the server to test
python main.py --mode stdio

# Test with MCP Inspector
npx @modelcontextprotocol/inspector python main.py --mode stdio
```

### 4. Verify Everything Works

```bash
# Test listing feeds
# In MCP Inspector, call list_feeds

# Test searching
# In MCP Inspector, call search_feed with feed_name="freecodecamp_news" and query="python"
```

## 📡 Adding a New Feed Source

Adding a new RSS feed source is straightforward! Follow these steps:

### Step 1: Create Your Feed Module

Create a new file in `src/feeds/` (e.g., `my_feed.py`):

```python
"""
My Custom Feed Module

Description of what this feed provides.

Author: Your Name
Date: YYYY-MM-DD
"""

import feedparser
from typing import List
from .base import BaseFeed, FeedItem


class MyCustomFeed(BaseFeed):
    """
    Description of your feed source.
    
    What content it provides, who maintains it, etc.
    
    Example:
        >>> feed = MyCustomFeed()
        >>> results = feed.search("python", max_results=5)
    """
    
    @property
    def name(self) -> str:
        """Unique identifier (snake_case)."""
        return "my_custom_feed"
    
    @property
    def display_name(self) -> str:
        """Human-readable name."""
        return "My Custom Feed"
    
    @property
    def description(self) -> str:
        """Brief description."""
        return "Description of what this feed contains"
    
    def get_feed_url(self) -> str:
        """RSS feed URL."""
        return "https://example.com/feed.xml"
    
    def search(self, query: str, max_results: int = 5) -> List[FeedItem]:
        """
        Search the feed for items matching the query.
        
        Args:
            query: Search query (case-insensitive recommended)
            max_results: Maximum items to return
            
        Returns:
            List of matching FeedItem objects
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
                
                # Search logic
                if (query_lower in title.lower() or 
                    query_lower in description.lower()):
                    
                    item = FeedItem(
                        title=title,
                        url=entry.get("link", ""),
                        description=description[:200] + "..." if len(description) > 200 else description,
                        published=entry.get("published", None),
                        source=self.name,
                        author=entry.get("author", None)
                    )
                    results.append(item)
                    
                    if len(results) >= max_results:
                        break
                        
        except Exception as e:
            print(f"Error fetching {self.name} feed: {e}")
            return []
        
        return results
```

### Step 2: Register Your Feed

Edit `src/feeds/__init__.py`:

```python
# Add your import at the top
from .my_feed import MyCustomFeed

# Add to __all__ list
__all__ = [
    # ... existing feeds ...
    'MyCustomFeed',
]

# Register in register_default_feeds() function
def register_default_feeds() -> FeedRegistry:
    registry = get_global_registry()
    
    # ... existing registrations ...
    
    # Register your new feed
    registry.register(MyCustomFeed())
    
    return registry
```

### Step 3: Test Your Feed

```bash
# Run the server
python main.py --mode stdio

# In MCP Inspector:
# 1. Call list_feeds - verify your feed appears
# 2. Call search_feed with your feed_name - verify it returns results
```

### Step 4: Update Documentation

Update `README.md` to include your feed in the Available Feed Sources section:

```markdown
### Your Feed Name
- **Name:** `your_feed_name`
- **Content:** Description of content
- **Source:** Feed URL
```

### Step 5: Submit Pull Request

See [Pull Request Process](#pull-request-process) below.

## 🎨 Style Guidelines

### Python Code Style

We follow PEP 8 with some modifications:
- **Line length**: 100 characters max
- **Quotes**: Use double quotes for strings
- **Docstrings**: Google style docstrings
- **Type hints**: Use type hints for all function parameters and returns

### Example:

```python
def search_feed(
    self, 
    query: str, 
    max_results: int = 5
) -> List[FeedItem]:
    """
    Search the feed for items matching the query.
    
    Args:
        query: Search query string
        max_results: Maximum number of results to return
        
    Returns:
        List of matching FeedItem objects
        
    Raises:
        ValueError: If query is invalid
    """
    # Implementation here
```

### Code Formatting

Before submitting, run:

```bash
# Format with black
black src/ main.py

# Check with flake8
flake8 src/ main.py

# Type checking (optional)
mypy src/
```

## 💬 Commit Messages

Use clear, descriptive commit messages:

- **feat:** New feature
- **fix:** Bug fix
- **docs:** Documentation changes
- **style:** Code style changes (formatting, no logic change)
- **refactor:** Code refactoring
- **test:** Adding or updating tests
- **chore:** Maintenance tasks

### Examples:

```
feat: add Reddit programming feed
fix: handle empty feed entries gracefully
docs: update README with new feed instructions
style: format code with black
```

## 🔀 Pull Request Process

1. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/my-new-feed
   ```

2. **Make your changes** following the guidelines above

3. **Test thoroughly**:
   - Run the server
   - Test with MCP Inspector
   - Verify no regressions

4. **Update documentation**:
   - Add your feed to README.md
   - Update docstrings if needed
   - Add examples if applicable

5. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: add my custom feed source"
   ```

6. **Push to your fork**:
   ```bash
   git push origin feature/my-new-feed
   ```

7. **Create a Pull Request** on GitHub:
   - Use a clear title
   - Describe what you changed and why
   - Reference any related issues
   - Include test results

8. **Address review comments** if any

9. **Wait for approval** and merge!

## 📝 Checklist for New Feed Contributions

Before submitting your PR, ensure:

- [ ] Feed extends `BaseFeed` class properly
- [ ] All abstract methods are implemented
- [ ] Feed is registered in `src/feeds/__init__.py`
- [ ] Feed appears in `list_feeds` tool output
- [ ] `search_feed` works with your feed
- [ ] Error handling is implemented (try/except blocks)
- [ ] Code follows style guidelines (ran black, flake8)
- [ ] README.md is updated with your feed info
- [ ] No hardcoded credentials or secrets
- [ ] Feed URL is publicly accessible

## 🐛 Reporting Security Issues

If you discover a security vulnerability, please:
1. **DO NOT** open a public issue
2. Email the maintainers directly
3. Allow time for a fix before disclosure

## 📞 Questions?

- Open an issue with the "question" label
- Check existing issues and discussions
- Read the README.md thoroughly

## 🎉 Recognition

Contributors will be recognized in our README.md (coming soon)!

Thank you for contributing to MCP RSS Feed Searcher! 🚀
