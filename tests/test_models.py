"""Tests for the Story model."""

import pytest
from termi_news.models import Story


class TestStory:
    """Test the Story model."""

    def test_story_creation(self):
        """Test creating a Story instance."""
        story = Story(
            id=12345,
            title="Test Story Title",
            url="https://example.com/test",
            score=100,
            by="testuser",
            time=1640995200,  # 2022-01-01 00:00:00 UTC
            descendants=25,
        )

        assert story.id == 12345
        assert story.title == "Test Story Title"
        assert story.url == "https://example.com/test"
        assert story.score == 100
        assert story.by == "testuser"
        assert story.time == 1640995200
        assert story.descendants == 25

    def test_story_without_url(self):
        """Test creating a Story without a URL."""
        story = Story(
            id=12345,
            title="Test Story Title",
            url=None,
            score=100,
            by="testuser",
            time=1640995200,
            descendants=25,
        )

        assert story.url is None
        assert story.comment_url == "https://news.ycombinator.com/item?id=12345"

    def test_display_title_short(self):
        """Test display_title for short titles."""
        story = Story(
            id=12345,
            title="Short Title",
            url="https://example.com/test",
            score=100,
            by="testuser",
            time=1640995200,
            descendants=25,
        )

        assert story.display_title == "Short Title"

    def test_display_title_long(self):
        """Test display_title for long titles."""
        long_title = "This is a very long title that exceeds the maximum length limit and should be truncated with ellipsis"
        story = Story(
            id=12345,
            title=long_title,
            url="https://example.com/test",
            score=100,
            by="testuser",
            time=1640995200,
            descendants=25,
        )

        assert len(story.display_title) == 80
        assert story.display_title.endswith("...")

    def test_display_url_with_url(self):
        """Test display_url when URL is provided."""
        story = Story(
            id=12345,
            title="Test Story",
            url="https://www.example.com/path/to/article",
            score=100,
            by="testuser",
            time=1640995200,
            descendants=25,
        )

        assert "example.com" in story.display_url
        assert story.display_url.startswith("example.com")

    def test_display_url_without_url(self):
        """Test display_url when no URL is provided."""
        story = Story(
            id=12345,
            title="Test Story",
            url=None,
            score=100,
            by="testuser",
            time=1640995200,
            descendants=25,
        )

        assert story.display_url == story.comment_url
