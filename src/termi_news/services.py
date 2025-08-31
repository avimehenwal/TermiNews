"""Services for fetching Hacker News data."""

import asyncio
import time
from typing import List, Optional, Dict, Tuple
import httpx

from .models import Story


class HackerNewsService:
    """Service for interacting with the Hacker News API."""

    BASE_URL = "https://hacker-news.firebaseio.com/v0"
    
    def __init__(self, cache_ttl: int = 300):  # 5 minutes default
        self.client = httpx.AsyncClient(timeout=10.0)
        self.cache: Dict[str, Tuple[List[Story], float]] = {}
        self.cache_ttl = cache_ttl
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    def _get_cache_key(self, limit: int) -> str:
        """Generate cache key for stories."""
        return f"top_stories_{limit}"
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cache is still valid."""
        if cache_key not in self.cache:
            return False
        
        _, timestamp = self.cache[cache_key]
        return (time.time() - timestamp) < self.cache_ttl
    
    def _get_from_cache(self, cache_key: str) -> Optional[List[Story]]:
        """Get stories from cache if valid."""
        if self._is_cache_valid(cache_key):
            stories, _ = self.cache[cache_key]
            return stories
        return None
    
    def _set_cache(self, cache_key: str, stories: List[Story]) -> None:
        """Set stories in cache with current timestamp."""
        self.cache[cache_key] = (stories, time.time())
    
    def clear_cache(self) -> None:
        """Clear all cached data."""
        self.cache.clear()
    
    def get_cache_info(self) -> Dict[str, float]:
        """Get cache information for debugging."""
        info = {}
        for key, (_, timestamp) in self.cache.items():
            age = time.time() - timestamp
            info[key] = age
        return info

    async def get_top_stories(self, limit: int = 5, use_cache: bool = True) -> List[Story]:
        """Get the top stories from Hacker News."""
        cache_key = self._get_cache_key(limit)
        
        # Try to get from cache first
        if use_cache:
            cached_stories = self._get_from_cache(cache_key)
            if cached_stories:
                return cached_stories
        
        try:
            # Get top story IDs
            response = await self.client.get(f"{self.BASE_URL}/topstories.json")
            response.raise_for_status()
            top_story_ids = response.json()[:limit]

            # Fetch story details concurrently
            tasks = [self._get_story(story_id) for story_id in top_story_ids]
            stories = await asyncio.gather(*tasks, return_exceptions=True)

            # Filter out any failed requests and sort by score
            valid_stories = [s for s in stories if isinstance(s, Story)]
            valid_stories.sort(key=lambda x: x.score, reverse=True)
            
            # Cache the results
            if use_cache and valid_stories:
                self._set_cache(cache_key, valid_stories)

            return valid_stories

        except Exception as e:
            # Return cached data if available, even if expired
            if cache_key in self.cache:
                stories, _ = self.cache[cache_key]
                return stories
            # Return empty list on error
            return []

    async def _get_story(self, story_id: int) -> Optional[Story]:
        """Fetch a single story by ID."""
        try:
            response = await self.client.get(f"{self.BASE_URL}/item/{story_id}.json")
            response.raise_for_status()
            data = response.json()

            if not data or data.get("type") != "story":
                return None

            return Story(
                id=data["id"],
                title=data.get("title", ""),
                url=data.get("url"),
                score=data.get("score", 0),
                by=data.get("by", "unknown"),
                time=data.get("time", 0),
                descendants=data.get("descendants", 0),
            )

        except Exception:
            return None

    def format_time_ago(self, timestamp: int) -> str:
        """Format timestamp as relative time."""
        now = int(time.time())
        diff = now - timestamp

        if diff < 60:
            return "just now"
        elif diff < 3600:
            minutes = diff // 60
            return f"{minutes}m ago"
        elif diff < 86400:
            hours = diff // 3600
            return f"{hours}h ago"
        else:
            days = diff // 86400
            return f"{days}d ago"
