#!/usr/bin/env python3
"""
Demo script for TermiNews.

This script demonstrates how to use the TermiNews application
programmatically and shows the fetched stories.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from termi_news.services import HackerNewsService
from termi_news.models import Story


async def demo_fetch_stories():
    """Demonstrate fetching stories from Hacker News."""
    print("🚀 TermiNews Demo - Fetching Hacker News Stories")
    print("=" * 50)
    
    service = HackerNewsService()
    
    try:
        print("📡 Fetching top 5 stories...")
        stories = await service.get_top_stories(5)
        
        if not stories:
            print("❌ No stories found")
            return
        
        print(f"✅ Found {len(stories)} stories\n")
        
        for i, story in enumerate(stories, 1):
            print(f"📰 Story {i}:")
            print(f"   Title: {story.title}")
            print(f"   Author: {story.by}")
            print(f"   Score: {story.score} points")
            print(f"   Comments: {story.descendants}")
            print(f"   URL: {story.url or 'No URL (discussion only)'}")
            print(f"   Time: {service.format_time_ago(story.time)}")
            print()
        
        print("🎯 Demo completed successfully!")
        print("\nTo run the full TUI application:")
        print("  uv run terminews")
        print("  # or")
        print("  uv run python -m termi_news")
        
    except Exception as e:
        print(f"❌ Error during demo: {e}")
    
    finally:
        await service.close()


def main():
    """Main entry point."""
    try:
        asyncio.run(demo_fetch_stories())
    except KeyboardInterrupt:
        print("\n👋 Demo interrupted by user")
    except Exception as e:
        print(f"💥 Unexpected error: {e}")


if __name__ == "__main__":
    main()
