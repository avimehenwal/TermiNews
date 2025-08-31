"""Custom widgets for the TermiNews application."""

import webbrowser
from typing import List
from textual.app import ComposeResult
from textual.containers import Container, Vertical
from textual.widgets import Static, Button, Label, DataTable
from textual.widget import Widget
from textual.reactive import reactive
from textual import events
from textual.binding import Binding

from .models import Story


class StoryCard(Widget):
    """A card widget displaying a single news story."""

    def __init__(self, story: Story, **kwargs):
        super().__init__(**kwargs)
        self.story = story

    def compose(self) -> ComposeResult:
        """Compose the story card."""
        with Container(classes="story-card"):
            # Title
            yield Label(self.story.display_title, classes="story-title", markup=False)

            # Meta information
            with Container(classes="story-meta"):
                yield Label(f"📊 {self.story.score} points", classes="story-score")
                yield Label(f"👤 {self.story.by}", classes="story-author")
                yield Label(
                    f"💬 {self.story.descendants} comments", classes="story-comments"
                )

            # URL display
            yield Label(f"🔗 {self.story.display_url}", classes="story-url")

            # Action buttons
            with Container(classes="story-actions"):
                yield Button("Open Story", variant="primary", classes="open-story-btn")
                yield Button("Comments", variant="default", classes="comments-btn")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.has_class("open-story-btn"):
            url = self.story.url or self.story.comment_url
            webbrowser.open(url)
        elif event.button.has_class("comments-btn"):
            webbrowser.open(self.story.comment_url)


class StoryList(Widget):
    """A list widget displaying multiple news stories using DataTable."""

    BINDINGS = [
        Binding("j", "cursor_down", "Down", show=True),
        Binding("k", "cursor_up", "Up", show=True),
        Binding("h", "cursor_left", "Left", show=True),
        Binding("l", "cursor_right", "Right", show=True),
        Binding("enter", "open_story", "Open Story", show=True),
    ]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.stories = []
        self.table = None

    def compose(self) -> ComposeResult:
        """Compose the story list."""
        with Vertical(classes="story-list"):
            yield Static("Loading stories...", classes="loading")
            yield DataTable(id="stories-table", classes="hidden")

    def on_mount(self) -> None:
        """Called when the widget is mounted."""
        self.table = self.query_one("#stories-table", DataTable)
        # Ensure the table can receive key events
        if self.table:
            self.table.focus()
            # Configure the table to handle key events properly
            self.table.cursor_type = "row"

    def update_stories(self, stories: List[Story]) -> None:
        """Update the stories displayed."""
        self.stories = stories
        
        # Get the widgets
        loading = self.query_one(".loading", Static)
        table = self.query_one("#stories-table", DataTable)
        
        # Remove loading message
        if loading:
            loading.remove()
        
        # Show table
        table.remove_class("hidden")
        
        # Clear existing data
        table.clear()
        
        # Add columns
        table.add_columns("Rank", "Title", "Score", "Author", "Comments", "URL")
        
        # Add rows
        for i, story in enumerate(stories, 1):
            url = story.display_url
            if len(url) > 40:
                url = url[:37] + "..."
            
            table.add_row(
                str(i),
                story.display_title,
                str(story.score),
                story.by,
                str(story.descendants),
                url
            )
        
        # Set focus to the table for navigation and ensure it can receive key events
        table.focus()
        
        # Force refresh
        self.refresh()

    def action_cursor_down(self) -> None:
        """Move cursor down (Vim j)."""
        if self.table and self.stories:
            current_row = self.table.cursor_row or 0
            if current_row < len(self.stories) - 1:
                self.table.move_cursor(row=current_row + 1, column=0)
                self.highlight_current_story(current_row + 1)
                self.notify(f"Down: Row {current_row + 1}")

    def action_cursor_up(self) -> None:
        """Move cursor up (Vim k)."""
        if self.table and self.stories:
            current_row = self.table.cursor_row or 0
            if current_row > 0:
                self.table.move_cursor(row=current_row - 1, column=0)
                self.highlight_current_story(current_row - 1)
                self.notify(f"Up: Row {current_row - 1}")

    def action_cursor_left(self) -> None:
        """Move cursor left (Vim h)."""
        if self.table:
            current_column = self.table.cursor_column or 0
            if current_column > 0:
                self.table.move_cursor(column=current_column - 1)
                self.notify(f"Left: Column {current_column - 1}")

    def action_cursor_right(self) -> None:
        """Move cursor right (Vim l)."""
        if self.table:
            current_column = self.table.cursor_column or 0
            if current_column < 5:  # 6 columns (0-5)
                self.table.move_cursor(column=current_column + 1)
                self.notify(f"Right: Column {current_column + 1}")

    def action_open_story(self) -> None:
        """Open the currently selected story."""
        if not self.table or not self.stories:
            self.notify("No table or stories available")
            return
            
        current_row = self.table.cursor_row
        if current_row is None or current_row < 0 or current_row >= len(self.stories):
            self.notify(f"Invalid row: {current_row}")
            return
            
        story = self.stories[current_row]
        url = story.url or story.comment_url
        
        # Show which story we're opening
        self.notify(f"Opening story {current_row + 1}: {story.display_title}")
        
        # Open in browser
        import webbrowser
        try:
            webbrowser.open(url)
            self.notify(f"✅ Opened: {story.display_title}")
        except Exception as e:
            self.notify(f"❌ Error opening URL: {str(e)}")

    def on_key(self, event: events.Key) -> None:
        """Handle key events at the widget level."""
        # Debug: log all key events
        self.notify(f"Key pressed: {event.key}")
        
        if event.key == "enter":
            self.notify("ENTER key detected at widget level")
            self.action_open_story()
        elif event.key == "j":
            self.action_cursor_down()
        elif event.key == "k":
            self.action_cursor_up()
        elif event.key == "h":
            self.action_cursor_left()
        elif event.key == "l":
            self.action_cursor_right()

    def highlight_current_story(self, row: int) -> None:
        """Highlight the currently selected story."""
        if 0 <= row < len(self.stories):
            story = self.stories[row]
            self.notify(f"Selected: {story.display_title}")

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle row selection in the data table."""
        # This will be called when a row is selected
        pass

    def on_data_table_cell_selected(self, event: DataTable.CellSelected) -> None:
        """Handle cell selection in the data table."""
        # This will be called when a cell is selected
        pass

    def on_data_table_header_selected(self, event: DataTable.HeaderSelected) -> None:
        """Handle header selection in the data table."""
        # This will be called when a header is selected
        pass

    def on_data_table_key(self, event: events.Key) -> None:
        """Handle key events directly from the DataTable."""
        if event.key == "enter":
            event.stop()
            self.notify("ENTER key detected in DataTable")
            self.action_open_story()
        elif event.key == "j":
            event.stop()
            self.action_cursor_down()
        elif event.key == "k":
            event.stop()
            self.action_cursor_up()
        elif event.key == "h":
            event.stop()
            self.action_cursor_left()
        elif event.key == "l":
            event.stop()
            self.action_cursor_right()

    def on_data_table_cell_clicked(self, event: DataTable.CellSelected) -> None:
        """Handle cell clicks in the data table."""
        # Open story when a cell is clicked
        if self.table and self.stories:
            current_row = event.cursor_row
            if current_row is not None and 0 <= current_row < len(self.stories):
                self.action_open_story()

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle row selection in the data table."""
        # When a row is selected, we can also open the story
        if self.table and self.stories:
            current_row = event.cursor_row
            if current_row is not None and 0 <= current_row < len(self.stories):
                self.notify(f"Row selected: {current_row}")



    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        """Handle row highlighting in the data table."""
        # Update the current story when row is highlighted
        if self.table and self.stories:
            current_row = event.cursor_row
            if 0 <= current_row < len(self.stories):
                story = self.stories[current_row]
                self.notify(f"Highlighted: {story.display_title}")

    def on_story_card_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses from story cards."""
        # This will bubble up from StoryCard widgets
        pass


class StatusBar(Widget):
    """A status bar showing current information."""

    status_text = reactive("Ready")
    story_count = reactive(0)

    def compose(self) -> ComposeResult:
        """Compose the status bar."""
        with Container(classes="status-bar"):
            yield Label(
                f"📰 {self.status_text} | Stories: {self.story_count}",
                classes="status-text",
            )

    def update_status(self, text: str, count: int = 0) -> None:
        """Update the status bar."""
        self.status_text = text
        self.story_count = count
        self.refresh()


class HelpOverlay(Widget):
    """A help overlay showing keybindings."""

    def compose(self) -> ComposeResult:
        """Compose the help overlay."""
        with Container(classes="help-overlay"):
            yield Label("📖 Keybindings", classes="help-title")
            yield Static(
                """
j/k     - Navigate up/down through stories
h/l     - Navigate left/right through columns
Enter   - Open selected story in browser
r       - Refresh stories (bypass cache)
c       - Clear cache
?       - Show help
q       - Quit application
            """,
                classes="help-content",
            )
