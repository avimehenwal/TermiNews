"""TermiNews - A terminal-based news reader for Hacker News."""

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .app import NewsApp
from .models import Story

__all__ = ["NewsApp", "Story"]
