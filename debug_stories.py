#!/usr/bin/env python3
"""
Debug script for TermiNews story loading.
"""

import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from termi_news.services import HackerNewsService
from termi_news.widgets import StoryList
from termi_news.app import NewsApp


async def debug_story_loading():
    """Debug the story loading process."""
    print("🐛 Debugging TermiNews Story Loading")
    print("=" * 50)
    
    # Test the service directly
    service = HackerNewsService()
    
    try:
        print("📡 Testing service.get_top_stories...")
        stories = await service.get_top_stories(5, use_cache=False)
        print(f"✅ Service returned {len(stories)} stories")
        
        for i, story in enumerate(stories):
            print(f"  {i+1}. {story.title[:60]}...")
            print(f"     Score: {story.score}, Author: {story.by}")
        
        print(f"\n📊 Story count: {len(stories)}")
        print(f"📊 First story title: {stories[0].title if stories else 'None'}")
        
    except Exception as e:
        print(f"❌ Service error: {e}")
    
    finally:
        await service.close()


def main():
    """Main entry point."""
    try:
        asyncio.run(debug_story_loading())
    except Exception as e:
        print(f"💥 Error: {e}")


if __name__ == "__main__":
    main()
