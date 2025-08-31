"""Tests for the HackerNewsService."""

import pytest
import asyncio
import time
from unittest.mock import AsyncMock, patch, MagicMock
from termi_news.services import HackerNewsService
from termi_news.models import Story


class TestHackerNewsService:
    """Test the HackerNewsService."""

    @pytest.fixture
    def service(self):
        """Create a service instance for testing."""
        return HackerNewsService()

    @pytest.fixture
    def mock_story_data(self):
        """Mock story data for testing."""
        return {
            "id": 12345,
            "type": "story",
            "title": "Test Story",
            "url": "https://example.com/test",
            "score": 100,
            "by": "testuser",
            "time": 1640995200,
            "descendants": 25,
        }

    @pytest.mark.asyncio
    async def test_service_initialization(self, service):
        """Test service initialization."""
        assert service.BASE_URL == "https://hacker-news.firebaseio.com/v0"
        assert service.client is not None

    @pytest.mark.asyncio
    async def test_service_close(self, service):
        """Test service close method."""
        await service.close()
        # The client should be closed

    @pytest.mark.asyncio
    async def test_get_story_success(self, service, mock_story_data):
        """Test successful story retrieval."""
        with patch.object(service.client, "get") as mock_get:
            mock_response = MagicMock()
            mock_response.raise_for_status.return_value = None
            mock_response.json.return_value = mock_story_data
            mock_get.return_value = mock_response

            story = await service._get_story(12345)

            assert story is not None
            assert story.id == 12345
            assert story.title == "Test Story"
            assert story.url == "https://example.com/test"
            assert story.score == 100
            assert story.by == "testuser"
            assert story.descendants == 25

    @pytest.mark.asyncio
    async def test_get_story_not_story_type(self, service):
        """Test story retrieval for non-story items."""
        mock_data = {"id": 12345, "type": "comment", "text": "This is a comment"}

        with patch.object(service.client, "get") as mock_get:
            mock_response = MagicMock()
            mock_response.raise_for_status.return_value = None
            mock_response.json.return_value = mock_data
            mock_get.return_value = mock_response

            story = await service._get_story(12345)

            assert story is None

    @pytest.mark.asyncio
    async def test_get_story_exception(self, service):
        """Test story retrieval with exception."""
        with patch.object(service.client, "get") as mock_get:
            mock_get.side_effect = Exception("Network error")

            story = await service._get_story(12345)

            assert story is None

    @pytest.mark.asyncio
    async def test_get_top_stories_success(self, service):
        """Test successful top stories retrieval."""
        mock_story_ids = [1, 2, 3, 4, 5]
        mock_stories = [
            Story(
                id=i,
                title=f"Story {i}",
                url=f"https://example.com/{i}",
                score=100 - i,
                by="user",
                time=1640995200,
                descendants=10,
            )
            for i in range(1, 6)
        ]

        with patch.object(service.client, "get") as mock_get:
            # Mock the top stories response
            mock_top_response = MagicMock()
            mock_top_response.raise_for_status.return_value = None
            mock_top_response.json.return_value = mock_story_ids
            mock_get.return_value = mock_top_response

            # Mock individual story responses
            with patch.object(service, "_get_story") as mock_get_story:
                mock_get_story.side_effect = mock_stories

                stories = await service.get_top_stories(5)

                assert len(stories) == 5
                # Stories should be sorted by score (descending)
                assert stories[0].score == 99  # Story 2
                assert stories[-1].score == 95  # Story 5

    @pytest.mark.asyncio
    async def test_get_top_stories_exception(self, service):
        """Test top stories retrieval with exception."""
        with patch.object(service.client, "get") as mock_get:
            mock_get.side_effect = Exception("Network error")

            stories = await service.get_top_stories(5)

            assert stories == []

    def test_format_time_ago(self, service):
        """Test time formatting."""
        now = int(time.time())  # Current time

        # Just now
        assert service.format_time_ago(now) == "just now"

        # Minutes ago
        assert service.format_time_ago(now - 1800) == "30m ago"

        # Hours ago
        assert service.format_time_ago(now - 7200) == "2h ago"

        # Days ago
        assert service.format_time_ago(now - 172800) == "2d ago"
