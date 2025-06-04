from textual.app import ComposeResult
from textual.containers import Vertical, VerticalScroll
from textual.widgets import Input

from ..widgets.message_container import MessageContainer


class ChatView(Vertical):
    """Main chat interface view."""

    DEFAULT_CSS = """
    ChatView {
        background: $primary;
        padding: 0;
    }
    
    #chat-container {
        height: 1fr;
        padding: 1;
        background: $primary;
        overflow-y: auto;
        scrollbar-size: 1 1;
        scrollbar-background: $surface-bg;
        scrollbar-color: $secondary-bg;
    }
    
    #chat-input {
        height: 3;
        dock: bottom;
        margin: 1;
        border: solid $input-border;
        background: $input-bg;
        color: $primary-text;
        padding: 1 2;
    }
    
    #chat-input:focus {
        border: solid $input-border-focus;
        background: $input-bg;
        color: $primary-text;
    }
    """

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="chat-container"):
            yield MessageContainer(
                "Welcome to Voice Assistant! Type a message or use voice input (Shift+Shift).",
                is_user=False,
                show_label=False
            )

        yield Input(
            placeholder="Type your message here...",
            id="chat-input"
        )

    def add_message(self, content: str, is_user: bool = True) -> None:
        """Add a message to the chat."""
        container = self.query_one("#chat-container", VerticalScroll)

        message_widget = MessageContainer(content, is_user=is_user, show_label=True)
        container.mount(message_widget)
        container.scroll_end(animate=False)

    def clear_input(self) -> None:
        """Clear the input field."""
        input_widget = self.query_one("#chat-input", Input)
        input_widget.value = ""

    async def focus_input(self) -> None:
        """Focus the input field."""
        input_widget = self.query_one("#chat-input", Input)
        input_widget.focus()

    def update_last_message(self, content: str) -> None:
        """Update the content of the last message."""
        container = self.query_one("#chat-container", VerticalScroll)

        # Get all message container widgets
        messages = list(container.query(MessageContainer).results())
        if messages:
            # Update the last message content
            last_message = messages[-1]
            last_message.update_content(content)

