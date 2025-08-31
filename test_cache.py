#!/usr/bin/env python3
"""
Cache test script for TermiNews.

This script demonstrates the caching functionality of the HackerNewsService.
"""

import asyncio
import time
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from termi_news.services import HackerNewsService


async def test_caching():
    """Test the caching functionality."""
    print("🧪 Testing TermiNews Caching Functionality")
    print("=" * 50)
    
    # Create service with 10 second cache TTL for testing
    service = HackerNewsService(cache_ttl=10)
    
    try:
        print("📡 First request (should hit API)...")
        start_time = time.time()
        stories1 = await service.get_top_stories(3, use_cache=True)
        api_time = time.time() - start_time
        
        print(f"✅ Got {len(stories1)} stories in {api_time:.2f}s")
        print(f"📊 Cache info: {service.get_cache_info()}")
        
        print("\n📡 Second request (should hit cache)...")
        start_time = time.time()
        stories2 = await service.get_top_stories(3, use_cache=True)
        cache_time = time.time() - start_time
        
        print(f"✅ Got {len(stories2)} stories in {cache_time:.2f}s")
        print(f"📊 Cache info: {service.get_cache_info()}")
        
        print(f"\n🚀 Speed improvement: {api_time/cache_time:.1f}x faster with cache!")
        
        print("\n📡 Third request (bypass cache)...")
        start_time = time.time()
        stories3 = await service.get_top_stories(3, use_cache=False)
        fresh_time = time.time() - start_time
        
        print(f"✅ Got {len(stories3)} stories in {fresh_time:.2f}s")
        
        print("\n🧹 Clearing cache...")
        service.clear_cache()
        print(f"📊 Cache info after clear: {service.get_cache_info()}")
        
        print("\n📡 Fourth request (should hit API again)...")
        start_time = time.time()
        stories4 = await service.get_top_stories(3, use_cache=True)
        api_time2 = time.time() - start_time
        
        print(f"✅ Got {len(stories4)} stories in {api_time2:.2f}s")
        
        print("\n🎯 Cache test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during cache test: {e}")
    
    finally:
        await service.close()


def main():
    """Main entry point."""
    try:
        asyncio.run(test_caching())
    except KeyboardInterrupt:
        print("\n👋 Cache test interrupted by user")
    except Exception as e:
        print(f"💥 Unexpected error: {e}")


if __name__ == "__main__":
    main()
