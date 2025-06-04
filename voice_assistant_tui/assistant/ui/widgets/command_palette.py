from collections.abc import Callable

from textual import events
from textual.app import ComposeResult
from textual.containers import Vertical, VerticalScroll
from textual.reactive import reactive
from textual.widgets import Input, Label, Static


class CommandItem(Static):
    """A single command in the palette."""

    DEFAULT_CSS = """
    CommandItem {
        padding: 0 1;
        height: 1;
    }
    
    CommandItem:hover {
        background: $accent;
        color: $background;
    }
    
    CommandItem.selected {
        background: $primary;
        color: $background;
    }
    """

    def __init__(
        self,
        name: str,
        description: str,
        action: Callable[[], None],
        category: str = "Commands"
    ) -> None:
        super().__init__()
        self.command_name = name
        self.command_description = description
        self.action = action
        self.category = category
        self.update(f"{name} - {description}")


class CommandPalette(Vertical):
    """Command palette with fuzzy search."""

    DEFAULT_CSS = """
    CommandPalette {
        width: 60;
        height: 20;
        background: $panel;
        border: thick $primary;
        padding: 1;
    }
    
    #command-search {
        margin-bottom: 1;
        background: $surface;
    }
    
    #command-list {
        height: 1fr;
        background: $surface;
        scrollbar-size: 1 1;
    }
    
    .category-header {
        text-style: bold;
        color: $text-muted;
        margin: 1 0 0 0;
    }
    """

    search_query = reactive("")
    selected_index = reactive(0)

    def __init__(self) -> None:
        super().__init__()
        self.commands: list[CommandItem] = []
        self.filtered_commands: list[CommandItem] = []
        self._populate_commands()

    def compose(self) -> ComposeResult:
        yield Input(
            placeholder="search commands, settings, tools...",
            id="command-search"
        )
        yield VerticalScroll(id="command-list")

    def _populate_commands(self) -> None:
        """Populate the command list."""
        # This will be extended by the app
        pass

    def add_command(
        self,
        name: str,
        description: str,
        action: Callable[[], None],
        category: str = "Commands"
    ) -> None:
        """Add a command to the palette."""
        command = CommandItem(name, description, action, category)
        self.commands.append(command)

    def on_mount(self) -> None:
        """Focus search input when mounted."""
        self.query_one("#command-search", Input).focus()
        self._update_filtered_list()

    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle search input changes."""
        if event.input.id == "command-search":
            self.search_query = event.value.lower()
            self._update_filtered_list()

    def _fuzzy_match(self, query: str, text: str) -> bool:
        """Simple fuzzy matching."""
        if not query:
            return True

        query = query.lower()
        text = text.lower()

        # Direct substring match
        if query in text:
            return True

        # Character-by-character fuzzy match
        query_idx = 0
        for char in text:
            if query_idx < len(query) and char == query[query_idx]:
                query_idx += 1

        return query_idx == len(query)

    def _update_filtered_list(self) -> None:
        """Update the filtered command list based on search."""
        # Filter commands
        if len(self.search_query) < 2:
            # Show all commands if query is too short
            self.filtered_commands = self.commands[:]
        else:
            self.filtered_commands = [
                cmd for cmd in self.commands
                if self._fuzzy_match(self.search_query, f"{cmd.command_name} {cmd.command_description}")
            ]

        # Update the list display
        command_list = self.query_one("#command-list", VerticalScroll)
        command_list.remove_children()

        # Group by category
        categories = {}
        for cmd in self.filtered_commands:
            if cmd.category not in categories:
                categories[cmd.category] = []
            categories[cmd.category].append(cmd)

        # Add to display
        for category, cmds in categories.items():
            if cmds:
                command_list.mount(Label(f"{category}:", classes="category-header"))
                for cmd in cmds:
                    command_list.mount(cmd)

        # Reset selection
        self.selected_index = 0
        self._update_selection()

    def _update_selection(self) -> None:
        """Update the visual selection."""
        command_list = self.query_one("#command-list", VerticalScroll)
        items = list(command_list.query(CommandItem).results())

        for i, item in enumerate(items):
            if i == self.selected_index:
                item.add_class("selected")
            else:
                item.remove_class("selected")

    async def on_key(self, event: events.Key) -> None:
        """Handle keyboard navigation."""
        items = list(self.query_one("#command-list").query(CommandItem).results())

        if event.key == "down" or (event.key == "n" and event.ctrl):
            if self.selected_index < len(items) - 1:
                self.selected_index += 1
                self._update_selection()
        elif event.key == "up" or (event.key == "p" and event.ctrl):
            if self.selected_index > 0:
                self.selected_index -= 1
                self._update_selection()
        elif event.key == "enter":
            if 0 <= self.selected_index < len(items):
                items[self.selected_index].action()
                # Close palette (handled by parent app)
                self.app.pop_screen()
        elif event.key == "escape":
            # Close palette
            self.app.pop_screen()
