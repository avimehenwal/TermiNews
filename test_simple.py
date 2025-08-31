#!/usr/bin/env python3
import asyncio
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test():
    try:
        from termi_news.services import HackerNewsService
        print("✅ Import successful")
        
        service = HackerNewsService()
        print("✅ Service created")
        
        stories = await service.get_top_stories(5, use_cache=False)
        print(f"✅ Got {len(stories)} stories")
        
        for i, story in enumerate(stories):
            print(f"  {i+1}. {story.title[:50]}...")
        
        await service.close()
        print("✅ Service closed")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
