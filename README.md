# TermiNews

A beautiful terminal-based news reader for Hacker News built with the Textual framework.

## Features

- 📰 Fetch top 5 Hacker News stories
- 🎨 Beautiful terminal user interface with Textual
- ⌨️ Vim-like keybindings for navigation
- 🔗 Clickable links to open stories
- 📱 Responsive design that works on any terminal size
- 🚀 Easy to extend with new news sources
- 💾 **Smart caching** for faster loading and offline support

## Installation

### From PyPI (when published)

```bash
pip install terminews
```

### From source

```bash
git clone https://github.com/yourusername/terminews.git
cd terminews
uv sync
uv run terminews
```

## Usage

Run the application:

```bash
terminews
```

### Keybindings

- `j/k` - Navigate up/down through stories
- `h/l` - Navigate left/right (if applicable)
- `Enter` - Open selected story in browser
- `r` - Refresh stories (bypass cache)
- `c` - Clear cache
- `?` - Show help
- `q` - Quit application

### Caching Features

TermiNews includes intelligent caching to improve performance:

- **Automatic Caching**: Stories are cached for 5 minutes by default
- **Cache Status**: Status bar shows when stories are loaded from cache
- **Force Refresh**: Use `r` key to bypass cache and fetch fresh stories
- **Cache Management**: Use `c` key to clear cache manually
- **Offline Support**: Cached stories available even when offline

## Development

### Setup

```bash
git clone https://github.com/yourusername/terminews.git
cd terminews
uv sync --extra dev
```

### Running tests

```bash
uv run pytest
```

### Code formatting

```bash
uv run black src/ tests/
uv run isort src/ tests/
```

### Type checking

```bash
uv run mypy src/
```

### Demo Scripts

Test the Hacker News API integration without the TUI:

```bash
# Basic demo
uv run python demo.py

# Cache functionality demo
uv run python test_cache.py
```

## Project Structure

```
terminews/
├── src/
│   └── termi_news/
│       ├── __init__.py
│       ├── main.py          # Main application entry point
│       ├── app.py           # Textual app definition
│       ├── widgets/         # Custom widgets
│       ├── services/        # News fetching services (with caching)
│       └── models/          # Data models
├── tests/                   # Test suite
├── pyproject.toml          # Project configuration
├── demo.py                 # API demo script
├── test_cache.py           # Cache testing script
└── README.md               # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run the test suite
6. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Acknowledgments

- [Textual](https://textual.textualize.io/) - The amazing TUI framework
- [Hacker News API](https://github.com/HackerNews/API) - For providing the news data
