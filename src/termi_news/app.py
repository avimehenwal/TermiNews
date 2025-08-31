"""Main Textual application for TermiNews."""

import asyncio
from typing import List
from textual.app import App, ComposeResult
from textual.containers import Container, Vertical
from textual.widgets import Header, Footer, Static, DataTable
from textual.binding import Binding
from textual import events
from textual.reactive import reactive

from .services import HackerNewsService
from .widgets import StoryList, StatusBar, HelpOverlay
from .models import Story


class NewsApp(App):
    """Main application for TermiNews."""

    CSS_PATH = "app.css"
    TITLE = "TermiNews - Hacker News Reader"
    SUB_TITLE = "Top 5 Stories"

    # App-level keybindings (only for app-wide actions)
    BINDINGS = [
        Binding("r", "refresh", "Refresh", show=True),
        Binding("c", "clear_cache", "Clear Cache", show=True),
        Binding("?", "toggle_help", "Help", show=True),
        Binding("q", "quit", "Quit", show=True),
    ]

    def __init__(self):
        super().__init__()
        self.news_service = HackerNewsService(cache_ttl=300)  # 5 minutes cache
        self.stories: List[Story] = []
        self.current_story_index = 0
        self.show_help = False
        self.cache_hit = False

    def compose(self) -> ComposeResult:
        """Compose the main application."""
        yield Header()

        with Container(id="main-container"):
            yield StatusBar(id="status-bar")

            with Vertical(id="content-area"):
                yield StoryList(id="story-list")

                # Help overlay (hidden by default)
                yield HelpOverlay(id="help-overlay", classes="hidden")

        yield Footer()

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        self.status_bar = self.query_one("#status-bar", StatusBar)
        self.story_list = self.query_one("#story-list", StoryList)
        self.help_overlay = self.query_one("#help-overlay", HelpOverlay)

        # Start loading stories
        asyncio.create_task(self.load_stories())

    async def load_stories(self) -> None:
        """Load stories from Hacker News API."""
        self.status_bar.update_status("Loading stories...", 0)

        try:
            # Check if we have cached stories first
            cache_info = self.news_service.get_cache_info()
            if cache_info:
                self.status_bar.update_status("Loading from cache...", 0)
            
            self.stories = await self.news_service.get_top_stories(5, use_cache=True)
            self.story_list.update_stories(self.stories)

            if self.stories:
                cache_status = " (cached)" if cache_info else " (fresh)"
                self.status_bar.update_status(
                    f"Loaded {len(self.stories)} stories{cache_status}", len(self.stories)
                )
            else:
                self.status_bar.update_status("No stories found", 0)

        except Exception as e:
            self.status_bar.update_status(f"Error: {str(e)}", 0)

    def action_refresh(self) -> None:
        """Refresh the stories (bypass cache)."""
        asyncio.create_task(self.load_stories_fresh())

    def action_clear_cache(self) -> None:
        """Clear the cache."""
        self.news_service.clear_cache()
        self.status_bar.update_status("Cache cleared", len(self.stories) if self.stories else 0)

    async def load_stories_fresh(self) -> None:
        """Load stories fresh from API (bypass cache)."""
        self.status_bar.update_status("Refreshing stories...", 0)

        try:
            self.stories = await self.news_service.get_top_stories(5, use_cache=False)
            self.story_list.update_stories(self.stories)

            if self.stories:
                self.status_bar.update_status(
                    f"Refreshed {len(self.stories)} stories (fresh)", len(self.stories)
                )
            else:
                self.status_bar.update_status("No stories found", 0)

        except Exception as e:
            self.status_bar.update_status(f"Error: {str(e)}", 0)

    def action_toggle_help(self) -> None:
        """Toggle the help overlay."""
        self.show_help = not self.show_help
        if self.show_help:
            self.help_overlay.remove_class("hidden")
        else:
            self.help_overlay.add_class("hidden")

    async def on_unmount(self) -> None:
        """Called when the app is unmounted."""
        await self.news_service.close()

    def on_key(self, event: events.Key) -> None:
        """Handle key events."""
        # Handle additional key events if needed
        # Don't call super() as it doesn't exist in Textual
        pass


def main():
    """Main entry point."""
    app = NewsApp()
    app.run()


if __name__ == "__main__":
    main()
