"""Data models for TermiNews."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Story:
    """Represents a Hacker News story."""

    id: int
    title: str
    url: Optional[str]
    score: int
    by: str
    time: int
    descendants: int  # number of comments

    @property
    def comment_url(self) -> str:
        """Get the URL for the story's comments page."""
        return f"https://news.ycombinator.com/item?id={self.id}"

    @property
    def display_title(self) -> str:
        """Get a display-friendly title."""
        if len(self.title) > 80:
            return self.title[:77] + "..."
        return self.title

    @property
    def display_url(self) -> str:
        """Get a display-friendly URL."""
        if not self.url:
            return self.comment_url

        # Extract domain from URL
        try:
            from urllib.parse import urlparse

            parsed = urlparse(self.url)
            domain = parsed.netloc
            if domain.startswith("www."):
                domain = domain[4:]
            return f"{domain}{parsed.path[:30]}{'...' if len(parsed.path) > 30 else ''}"
        except Exception:
            return self.url[:50] + "..." if len(self.url) > 50 else self.url
